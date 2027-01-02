# Bar volume block: add Bluetooth to the middle-click output cycle

## Purpose and observable outcome

Middle-clicking the i3blocks volume block must reach the Bluetooth speaker, not
only the front/rear jack pair. Today it runs
`set-dual-jack-audio --toggle-output`, which only swaps `speakers` and
`headphones`, so a connected `soundcore Boom 2` can never be selected from the
bar even though it is the audio default.

After this change one middle click walks `speakers -> headphones -> bluetooth
-> speakers` when a `bluez_output.*` sink exists, and stays
`speakers -> headphones` when it does not. Selecting an output moves the real
application streams with it (loopback streams from the dual-jack drop-in are
excluded), and the block icon follows the new sink.

## Current context

- `scripts/executable_set-dual-jack-audio` owns ALSA jack switching, the saved
  `~/.local/state/dual-jack-output` choice, and the ALC897 sink revival.
- `dot_config/i3blocks/scripts/executable_volume` maps `BLOCK_BUTTON=2` to
  `set-dual-jack-audio --toggle-output` and already prefers a running
  `bluez_output.*` sink and pins the `📶` icon on it.
- `scripts/executable_bt-pair` already moves real streams (excluding loopbacks)
  when it claims the speaker, so routing rules exist there; the cycle reuses
  the same filtering rather than moving loopbacks.
- `scripts/executable_volmix` keeps `--toggle-output` for Super+V; out of scope.
- Live incident state (2027-01-02): the Boom 2 was connected and default, but
  the only playing application stream was Spotify parked on `spotify_cable`,
  so nothing was audible on the speaker. Moving that stream fixed playback.

## Scope boundaries and non-goals

In scope: one cycle mode in the jack helper, the bar middle-click binding, tests
and `docs/audio/README.md`.

Out of scope: pairing/reconnect behaviour (`bt-autoconnect`, `bt-pair`), the
`HFP` SDP log noise, the login `ubs` default-sink policy, and `volmix` key
bindings.

## Assumptions and decisions

- Bluetooth is eligible only while a `bluez_output.*` sink exists, so the cycle
  cannot offer a dead output.
- `both` stays a plain/default state: cycling from `both` lands on `speakers`,
  matching the old toggle behaviour. It is not persisted change: the saved jack
  choice is only rewritten for `speakers`/`headphones`.
- Selecting Bluetooth leaves the ALSA jack switches untouched, so returning to
  a jack output restores whatever the saved jack state was.
- A jack target sets the default sink back to `alc897_dual_output` (falling back
  to the raw ALC897 hardware sink) and moves real app streams, then switches the
  ALSA mute map.

## Implementation checklist

- [x] Capture pre-existing dirty work (`git status --short`) before edits.
- [x] Record the postmortem lookup (no prior Bluetooth/bluez/HFP entry).
- [x] RED: extend `tests/test_dual_jack_audio.py` with cycle cases and update
  `tests/test_i3blocks_volume.py` for the new binding; confirm they fail.
- [x] GREEN: add `--cycle-output` to `scripts/executable_set-dual-jack-audio`.
- [x] Point the bar middle click at `--cycle-output`.
- [x] Update `docs/audio/README.md` and this plan.
- [x] Run the focused tests plus related regression tests.
- [x] Add a living postmortem for the "connected but silent" routing incident.

## Risks and rollback

- Routing moves streams; a wrong filter could move module-loopback inputs and
  break the dual-jack mapping. The awk filter excludes `media.name` loopbacks,
  and tests assert only the real stream moves.
- `--cycle-output` is a new flag; existing `--toggle-output` callers keep their
  behaviour, so rollback is reverting the bar binding.
- Protected dirty state: unrelated modified files (`docs/jarvis.md`, `sync-paths`,
  `docs/hex-dictation.md`, etc.) stay untouched and unstaged.

## Verification

- `python3 -m pytest tests/test_dual_jack_audio.py tests/test_i3blocks_volume.py -q`
- `bash scripts/executable_set-dual-jack-audio --help`
- Manual: middle click cycles speakers -> headphones -> bluetooth with the
  speaker on, and audio follows; with the speaker off the cycle stays between
  the two jack outputs.

## Progress and evidence

- RED: `tests/test_dual_jack_audio.py` cycle cases and the renamed
  `test_middle_click_cycles_audio_output` failed with
  `Unknown option; use --help.` and `'--cycle-output' not found`; 7 failures.
- First GREEN attempt exposed an awk detail: `index` is a builtin function, so
  assigning to it is a syntax error. Renamed the state variable to `id`.
- GREEN: `python3 -m pytest tests/test_dual_jack_audio.py
  tests/test_i3blocks_volume.py -q` → 29 passed, 28 subtests passed.
- Live helper run (`./scripts/executable_set-dual-jack-audio --cycle-output` ×3)
  printed `speakers`, `headphones`, `bluetooth`; default sink followed each step
  and the Spotify stream index moved back to the Boom 2 sink (`468347`).
- Live bar run (`BLOCK_BUTTON=2 ./dot_config/i3blocks/scripts/executable_volume`
  ×3) rendered `🔊50%`, `🎧50%`, `📶25%` and ended on the Bluetooth default.
- `bmoi-watch` applied both live copies; `cmp` confirms
  `~/scripts/set-dual-jack-audio` matches the repo file, and the live
  `~/.config/i3blocks/scripts/volume` carries `--cycle-output`.
- Postmortem ledger check:
  `postmortem_memory.py check --postmortem docs/postmortem/2027-01-02-boom2-connected-silent-routing.md`
  returned `finding_count: 413`, no errors. `search "bluetooth speaker default
  silent"` now returns `local-bluetooth-sink-parked-app-stream`.
- `tests/test_postmortem_memory.py` still reports one failure, but it is the
  pre-existing sandbox mismatch (`/home/example/coding` roots are absent here):
  the same 484 errors appear with `HEAD`'s `sources.json` in a temp knowledge
  directory.

## Review notes

- `--toggle-output` (used by `volmix`) keeps its two-jack behaviour; only the
  bar middle click moved to the wider cycle.
- `--output` still reports jack state only, so the bar icon logic is unchanged
  apart from the existing Bluetooth override.
- Cycling to Bluetooth leaves the ALSA jack switches as they were, so a later
  cycle back to a jack output restores the saved choice.
- Rollback: revert the bar binding to `--toggle-output`; the helper's old modes
  are untouched.
