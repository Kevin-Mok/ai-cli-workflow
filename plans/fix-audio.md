# ExecPlan: fix-audio stream mute diagnostic

## Purpose And Observable Outcome

Add `fix-audio`, a reusable CLI that finds and clears invisible
server-level mutes in the PipeWire/Pulse audio chain — the failure class
from
[2026-12-12](../docs/postmortem/2026-12-12-mpv-stream-server-mute.md),
where mpv played silently because its sink-input was muted at the server
layer while mpv itself showed no muted state. Default invocation fixes;
`--check` reports only. Installed as `~/scripts/fix-audio` via chezmoi.

## Current Context And Scope

- Incident: mpv sink-input `Mute: yes ... Corked: yes` at the PipeWire
  layer; the delivered MKV measured mean -25.2 dB / max -5.8 dB (real
  audio); `pactl set-sink-input-mute 100010 0` resolved it. mpv's UI never
  shows server-level stream mutes, so the failure is invisible to the
  player.
- Style anchor: `scripts/executable_yt-dl` (python, argparse, emoji CLI
  messages with `--plain`/`CLI_PLAIN=1`, offline tests with fake binaries
  in an isolated PATH, documented exit codes).
- Tool surface: `pactl` only (`get-default-sink`, `list sinks`,
  `list sink-inputs`, `set-sink-input-mute`, `set-sink-mute`). No wpctl
  dependency, no state written outside the audio server.

## Assumptions And Settled Decisions

1. Name: `scripts/executable_fix-audio` → installed `~/scripts/fix-audio`.
2. Default action is to fix: unmute server-muted sink-inputs and a muted
   default sink. `--check` reports only and exits nonzero when mutes
   exist, so it is usable as a scripted gate.
3. Corked (paused) streams are reported as `paused in its client — press
   play there` and never uncorked; volumes are never changed.
4. An optional positional pattern filters streams by case-insensitive
   app-name substring (e.g. `fix-audio mpv`).
5. The default sink and every sink-input print one line each with app
   name, sink name, volume or mute/cork state. Raw `pactl` output is never
   echoed; failures print a concise actionable error.
6. Exit codes: 0 = no mutes remain (clean or fixed), 1 = mutes remain
   (check mode) or a `pactl` call failed or was unparseable, 2 = usage
   error.
7. Non-goals: uncorking clients, volume changes, wireplumber state
   repair, file-level audio-level analysis (the postmortem's
   levels-first diagnostic stays a documented hint in `--check` output
   when nothing is muted).

## Ordered Implementation Checklist

- [x] Record incident postmortem (already committed as `1ed2b6f`).
- [x] Write this ExecPlan.
- [x] RED: `tests/test_fix_audio.py` offline contract tests with a fake
  `pactl`; 11 failures observed on the missing script.
- [x] GREEN: implement `scripts/executable_fix-audio`; two fixture
  defects found and fixed during the pass (a slice bug in the fake's
  command dispatch; check mode initially ignored default-sink mutes).
- [x] Update `docs/fix-audio.md`, `docs/smoke-tests.md` (Audio section),
  and the `README.md` scripts bullet.
- [x] Apply via chezmoi; live verification: healthy `--check` exit 0; a
  deliberately muted opencode stream flagged by `--check` (exit 1),
  restored by default mode (exit 0), final `--check` clean.
- [x] Update the incident postmortem with the fix script follow-up and
  move its ledger entry to the new report hash (`86aacb292757…`);
  refresh the `local-pipewire-stream-server-mute` finding remedy and
  guidance text.
- [x] Commit focused files and push per the handoff format.

## Risks, Edge Cases, Rollback

- Unmuting a stream the user deliberately muted server-side is the
  documented default behavior; `--check` exists for report-only use, and
  the README/doc state this clearly.
- `pactl` output formats vary; parsing is restricted to stable fields
  (`Sink Input #`, `Sink:`, `application.name`, `Mute:`, `Corked:`,
  `Name:`, `Volume: front`). Unparseable output exits 1 with an
  actionable message rather than guessing.
- Rollback: revert the single commit; remove with
  `chezmoi apply ~/scripts/fix-audio` from the previous source.

## Verification

- Offline: `python3 -m unittest discover -s tests -p 'test_fix_audio.py' -v`
  (RED before implementation, GREEN after).
- Install: `chezmoi apply ~/scripts/fix-audio` then `cmp` source vs
  installed.
- Live: `fix-audio --check` on the healthy chain (exit 0); mute an
  opencode sink-input with `pactl set-sink-input-mute <id> 1`, then
  `fix-audio` restores it (exit 0, stream reports unmuted).

## Progress, Evidence, And Review Notes

- Incident evidence and one-command resolution recorded in
  `docs/postmortem/2026-12-12-mpv-stream-server-mute.md` (committed
  `1ed2b6f`, pushed).
- RED evidence (Dec 12 2026): `python3 -m unittest discover -s tests -p
  'test_fix_audio.py' -v` → `Ran 11 tests ... FAILED (failures=11)`, all
  failing on `scripts/executable_fix-audio is not implemented`.
- GREEN evidence: same command → `Ran 11 tests ... OK` (11 ok). During the
  pass two defects were caught by the tests themselves: the fake pactl's
  command dispatch used a wrong slice (set-mute calls exited 64), and
  check mode initially ignored a muted default sink in its exit code.
  Both fixed; suite green afterwards.
- Install evidence: `chezmoi apply ~/scripts/fix-audio && cmp` →
  byte-identical.
- Live evidence (Dec 12 2026): healthy-chain `fix-audio --check` listed
  the default sink (`alc897_dual_output`, 41%, not muted) and every
  stream with true state (two corked streams correctly reported as
  `paused in its client`), exit 0. Deliberately muted opencode stream
  `99779` with `pactl set-sink-input-mute 99779 1`: `--check` flagged it
  and exited 1; default mode printed `MUTED, unmuted now` and exited 0;
  a final `--check` passed clean. The live listing also showed both mpv
  instances (the old paused one and the currently audible one), matching
  the user's "i hear it now".
- Boundary review: the late-discovered sibling
  `fix-aux-speaker-audio` (bash) fixes a different failure class —
  wrong-sink routing, service restarts, and moving every stream — and
  never inspects per-stream mute state, so the tools are complementary.
  The one overlapping action (default-sink unmute) is documented in both
  docs and the smoke tests; `docs/fix-audio.md` and the README bullet
  route routing/service failures to the sibling tool.
- Ledger: report hash moved to `86aacb292757c05d086e1f64a019a0f6f901c513
  0820a37d41abaacf59a23995` after the fix follow-up update, per the
  changed-report rule; finding remedy/verification refreshed in
  `sources.json` and `references/dnd-audio.md`.
