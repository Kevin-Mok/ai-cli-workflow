# Guarantee the scaled ai-pace zoom window

## Purpose and observable outcome

Windows+A opens the ai-pace dashboard on i3 workspace 7 in a 27pt Kitty window
that the monitor watcher immediately scales to the landing display. The raw
27pt window can no longer appear, even if `kitty-monitor-font.service` was
stopped by hand, crashed, or had not yet started after a login or i3 reload.

Observable outcome: press Windows+A with the watcher stopped; the dashboard
opens at its scaled size (`~/scripts/kitty-monitor-font status --plain` shows
the new window at `target`, about 16.07pt on HDMI-0) and
`systemctl --user is-active kitty-monitor-font.service` prints `active`.

## Current context and scope

- `dot_config/i3/config.tmpl` holds the Windows+A binding; the live
  `~/.config/i3/config` is a migration-preserved copy that is mirrored by hand
  because chezmoi does not manage it.
- `scripts/executable_kitty-monitor-font` runs the watcher; the machine runs
  `~/scripts/kitty-monitor-font watch`.
- `dot_config/kitty/monitor_font.py` scales per-output with ratios
  (HDMI-0 0.595, DVI-D-0 0.7437, DP-2 1.0) and keeps a per-OS-window baseline.
- `docs/postmortem/2026-12-15-kitty-monitor-font-reset-baseline.md` covers the
  earlier same-class incident.

In scope: the Windows+A binding, a new launcher script, the docs and the
incident record. Out of scope: changing the watcher adapter semantics or the
27pt override, and repairing the already-unregistered 2026-12-15 report.

## Assumptions and decisions

- Keep `font_size=27` on the binding. A window launched at the scaled size
  (16.07pt) would be captured as a new baseline and shrunk again
  (16.07 × 0.595 ≈ 9.56pt), so the override must stay at the 1.0-ratio baseline
  and the watcher must be up.
- `systemctl --user start` is idempotent, so the launcher can call it on every
  press; a start failure is reported but the launch still proceeds.
- The i3 `exec_always` login/reload restart keeps covering the normal path; the
  launcher covers the gap where that restart is delayed or the unit was stopped.

## Implementation checklist

- [x] Capture the dirty working tree and preserve unrelated edits.
- [x] Rewrite `tests/test_i3_ai_pace_binding.py` for workspace 7 plus the
  launcher, and observe RED against the old binding.
- [x] Add `scripts/executable_ai-pace-zoom` (help, argument validation, watcher
  start, then `exec kitty -o font_size=27 -e ai-pace`).
- [x] Point `dot_config/i3/config.tmpl` and the live `~/.config/i3/config` at
  the launcher.
- [x] Update `README.md`, `docs/smoke-tests.md` and
  `docs/kitty-monitor-font-sizing.md`.
- [x] Deploy the script and reload i3.
- [x] Record the incident report and register it in the postmortem ledger.

## Risks, edge cases, rollback

- A start failure leaves the raw 27pt window. The launcher warns on stderr, and
  `systemctl --user start kitty-monitor-font.service` still heals the window
  once the watcher is up.
- The live i3 config is hand-edited; both copies must stay in step or the
  template and runtime drift.
- Rollback: restore the binding to
  `bindsym Mod4+a workspace $ws7; exec $term -o font_size=27 -e ai-pace`, i3
  `-C` check and reload, and delete the launcher. No service or watcher change.

## Verification

- RED: `python3 -m unittest tests.test_i3_ai_pace_binding -v` failed on the
  old `exec $term -o font_size=27 -e ai-pace` binding.
- GREEN: the same command reports 3 tests OK; `tests.test_kitty_monitor_font`
  stays green (15 tests total).
- Live syntax: `i3 -C -c ~/.config/i3/config` exits 0 (only the pre-existing
  `wheel_up_cmd`/`wheel_down_cmd` deprecation errors), `i3-msg reload` returns
  success, and `i3-msg -t get_config` contains `ai-pace-zoom`.
- Stopped-watcher control: after `systemctl --user stop
  kitty-monitor-font.service`, `i3-msg 'exec --no-startup-id
  /home/kevin/scripts/ai-pace-zoom'` brought the service back to `active`.

## Progress and review notes

- The first binding change (workspace 4 → 7) captured font_size 27 verbatim and
  is what exposed the raw-baseline incident. The launcher turns that implicit
  ordering requirement into an explicit one.
- `systemctl --user enable kitty-monitor-font.service` was re-run so the watcher
  also starts at login, reducing the gap the launcher has to cover.
