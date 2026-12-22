# Windows+A ai-pace dashboard opened at raw 27pt after the font watcher stopped

- Symptom: pressing Windows+A on the tools workspace opened the ai-pace
  dashboard with giant 27pt text instead of the ~16pt scaled size. Every other
  terminal looked normal, so the watcher appeared healthy.
- Impact: the dashboard overflowed the right-hand screen and stayed unreadable
  until the window was closed; the table could not be read at that size.
- Evidence: the watcher unit journal shows
  `Stopping kitty-monitor-font.service` at 15:27:54 and
  `Started kitty-monitor-font.service` at 15:31:16, 3m22s apart. The stop was a
  clean `systemctl` stop (systemd logged `Stopping`/`Stopped`, not a crash
  exit), so `Restart=on-failure` and `RestartSec=3` could not fire. The
  dashboard window was opened in that window, so its per-window `font_size=27`
  override never got scaled. `~/scripts/kitty-monitor-font status --plain`
  after the restart reported `current 16.071pt  baseline 27.000pt  target
  16.071pt` for HDMI-0, confirming that the watcher was the only thing missing.
- Root cause: the Windows+A binding ran
  `kitty -o font_size=27 -e ai-pace` directly. 27pt is the 1.0-ratio baseline so
  the watcher's per-output ratios can scale it; without the watcher the window
  renders raw. The binding therefore depended on an external service being up,
  and nothing in the launch path enforced that ordering. An i3 `exec_always`
  restart covers login and reload only, and restarts on failure but not after a
  deliberate stop.
- Resolution: the new `~/scripts/ai-pace-zoom` launcher starts
  `kitty-monitor-font.service` (`systemctl --user start`, idempotent; a failure
  is reported but the launch continues) and then `exec`s
  `kitty -o font_size=27 -e ai-pace`. The Windows+A binding is now
  `bindsym Mod4+a workspace $ws7; exec $scripts_path/ai-pace-zoom` in both
  `dot_config/i3/config.tmpl` and the migration-preserved live
  `~/.config/i3/config`. `kitty-monitor-font.service` was also re-enabled so it
  starts with the session, shrinking the
  window the launcher has to cover.
- Verification: `systemctl --user stop kitty-monitor-font.service` followed by
  `i3-msg 'exec --no-startup-id /home/kevin/scripts/ai-pace-zoom'` returned the
  unit to `active` and the new window scaled to its output ratio.
  `python3 -m unittest tests.test_i3_ai_pace_binding tests.test_kitty_monitor_font`
  passes (15 tests, including the new launcher ordering assertion and the
  binding/no-Android checks). `i3 -C -c ~/.config/i3/config` exits 0 apart from
  the pre-existing `wheel_up_cmd`/`wheel_down_cmd` deprecations,
  `i3-msg reload` succeeds, and `i3-msg -t get_config` lists `ai-pace-zoom`.
- Remaining limit: the process that stopped the unit at 15:27:54 was not
  identified; the decisive evidence is systemd's clean stop, not a crash. The
  launcher makes the service requirement explicit at the point of use, so the
  unresolved stopper no longer produces a giant window.
- Status: verified fix. Activation verified live on 2026-12-22.
- Learning: a per-window font override that only works when a scaling service
  runs must start that service at the launch site, not rely on session
  autostart. `Restart=on-failure` does not cover a deliberate stop, so
  "the service will be up" is not a safe assumption for a binding.
