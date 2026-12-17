# ExecPlan: Automatic recovery for accidental default-sink mute

## Purpose And Observable Outcome

Add an audio autofix that clears unexpected PipeWire mute on the default sink
without defeating the intentional desktop mute controls. `fix-audio --watch`
runs as a systemd user service and unmutes the default sink when it becomes
muted outside the `audio-mute` toggle. Super+M / XF86AudioMute remains
authoritative: when it mutes the default sink it records intent, and the watcher
leaves that mute alone until the user unmutes again.

## Current Context And Scope

- Incident: `docs/postmortem/2026-12-16-chrome-silent-muted-default-sink.md`.
  Chrome was silent because `alc897_dual_output` was muted at 28%; Spotify
  played through `spotify_cable`, bypassing the muted default sink.
- Live probe 2026-12-16: `amixer -q -D pulse sset Master mute` mutes the
  default sink `alc897_dual_output` while leaving the hardware sink unmuted.
  `scripts/executable_audio-mute` uses that exact command, so a blind watcher
  would fight Super+M / XF86AudioMute.
- The i3blocks volume block and volmix mute the hardware sink, not the default
  sink, so they do not collide with the watcher.
- Files: `scripts/executable_fix-audio`, `scripts/executable_audio-mute`,
  `tests/test_fix_audio.py`, `tests/test_audio_mute.py`,
  `dot_config/systemd/user/audio-autofix.service`, `docs/fix-audio.md`,
  `docs/smoke-tests.md`, `README.md`, living postmortem/ledger.

## Assumptions And Settled Decisions

1. Watcher only touches the default sink's mute flag; it never unmutes stream
   or hardware-sink mutes and never changes volume or routing.
2. Intent is shared through the runtime directory already used by
   `audio-mute`: `${XDG_RUNTIME_DIR:-$HOME/.cache}/audio-mute/lock` serializes
   the toggle and watcher check, and `intentional-default-sink-mute` marks an
   active deliberate default-sink mute.
3. Watcher clears the marker whenever the default sink is observed unmuted, so
   stale markers cannot disable future autofix.
4. A manual non-watch `fix-audio` invocation remains explicit: if it clears a
   muted default sink, it also clears the intent marker.
5. The watcher avoids stream mutes because volmix mutes per-app streams
   intentionally and the postmortem fix targets the default sink.
6. Systemd user service runs `%h/scripts/fix-audio --watch`, restarts on
   failure, and is enabled under `default.target`.

## Ordered Implementation Checklist

- [x] Record initial protected dirty state before edits.
- [x] RED: extend offline tests for watch-mode accidental unmute, intentional
  marker suppression, marker clearing on unmute, no stream changes, flag
  validation, and audio-mute marker writes/removal.
- [x] GREEN: implement `--watch` and shared intent marker/lock in
  `fix-audio`; update `audio-mute` to write/remove the marker under the same
  lock.
- [x] Add `dot_config/systemd/user/audio-autofix.service`.
- [x] Update `docs/fix-audio.md`, `docs/smoke-tests.md`, `README.md`, and the
  living postmortem/ledger for the autofix follow-up.
- [x] Apply changed scripts and service with scoped chezmoi, reload user
  systemd, enable/start service, and verify live behavior.
- [x] Run focused tests, systemd-analyze verify, diff check, commit focused
  files, fetch-rebase, and push.

## Risks, Edge Cases, Rollback

- User mutes default sink through a third-party GUI that does not write the
  marker: watcher treats it as accidental and unmutes. Documented limitation;
  host mute controls use `audio-mute` or hardware sink.
- Runtime marker disappears at logout by design; a mute persisted across logout
  is treated as accidental on next login.
- Pre-existing unrelated dirty files, do not stage: `data/usage-history.json`,
  `dot_config/opencode/opencode.json`,
  `dot_config/opencode/private_opencode.json`, `scripts/executable_volmix`.
- Rollback: stop/disable `audio-autofix.service`, revert the scoped commit, and
  reapply changed scripts.

## Verification

- `python3 -m unittest discover -s tests -p 'test_fix_audio.py' -v`
- `python3 -m unittest discover -s tests -p 'test_audio_mute.py' -v`
- `python3 -m py_compile scripts/executable_fix-audio scripts/executable_audio-mute`
- `systemd-analyze verify dot_config/systemd/user/audio-autofix.service`
- Live: with service active, `amixer -D pulse sset Master mute` records marker
  and remains muted; `amixer -D pulse sset Master unmute` clears marker; an
  unmarked `pactl set-sink-mute "$(pactl get-default-sink)" 1` is auto-cleared
  by the service within a couple seconds.

## Progress, Evidence, And Review Notes

- Protected dirty state before edits: `M data/usage-history.json`, `D
  dot_config/opencode/opencode.json`, `M scripts/executable_volmix`, `??
  dot_config/opencode/private_opencode.json`.
- RED observed: new `--watch` tests failed with argparse `unrecognized
  arguments: --watch`; `audio-mute` marker assertions failed.
- GREEN: `test_fix_audio.py` 19 tests pass; `test_audio_mute.py` 4 tests pass;
  `py_compile` passes. Watch mode filters `pactl subscribe` to sink/server
  events so its own `pactl` checks do not create CPU-triggering client noise.
- Live initial service run: an unmarked `pactl set-sink-mute
  alc897_dual_output 1` was cleared and logged; `audio-mute --plain` wrote
  the marker and stayed muted until toggled back, then removed it.
- Final live verification after reapplying updated script and restarting
  service: service active, `NRestarts=0`, CPU usage only 1.8 ms over 3 idle
  seconds, unmarked default-sink mute cleared and logged, intentional
  `audio-mute` toggle stayed muted with marker and removed marker after toggle
  back; sink restored to `Mute: no` and no marker. `systemd-analyze verify`
  passed; targeted postmortem check passed with no errors.
