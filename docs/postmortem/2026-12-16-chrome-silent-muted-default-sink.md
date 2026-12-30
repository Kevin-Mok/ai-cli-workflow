# Chrome silent while Spotify played through separate sink

## Symptom and impact

Chrome's YouTube tab was playing, but no audio was audible. Spotify was audible at the same time.

## Lookup before remediation

- Query: `Chrome silent default sink muted Spotify fix-audio`.
- Match: `local-audio-sink-mute` (`verified_fix`, confirmed, runtime) plus `local-pipewire-stream-server-mute`.
- Applicability: default analog sink was explicitly muted while Chrome had a healthy active stream routed to it; the sink-mute finding applies.

## Evidence (2026-12-16, live)

- Default sink `alc897_dual_output` was `MUTED` at 28% (`wpctl` and `pactl`).
- Chrome sink input `308989` was uncorked, unmuted, at 100%, routed to `alc897_dual_output`.
- Spotify sink input `307779` was routed to `spotify_cable`, which is looped to the hardware sink by the headphone monitor; it bypassed the muted desktop sink.
- `fix-audio --check --plain` reported the muted default sink while the Chrome stream was audible.

## Cause

The shared desktop sink used by Chrome was muted. Spotify's dedicated `spotify_cable` routing remained outside that mute, so one player worked while the other stayed silent.

## Remedy and verification

- Unmuted `alc897_dual_output` with `pactl set-sink-mute alc897_dual_output 0`.
- Set the internal sink volume to 100% with `pactl set-sink-volume alc897_dual_output 100%`.
- Verified `pactl list sinks` reported `Mute: no` and 100%, Chrome remained uncorked/unmuted on the sink, and a 2-second capture of `alc897_dual_output` through `pw-cat` carried signal (peak 0.19, RMS 0.061).
- User confirmed the fix with `its playing rn`.

## Follow-up autofix (2026-12-16)

- Added `fix-audio --watch` and user unit `audio-autofix.service` to clear an unmarked mute on the current default sink without touching stream or hardware-sink mutes, volumes, or routing.
- `scripts/executable_audio-mute` now records intentional default-sink mute in runtime state under the shared `audio-mute` lock; the watcher honors that marker and clears stale markers once the sink is unmuted.
- Live verification with the service active: `pactl set-sink-mute "$(pactl get-default-sink)" 1` was auto-cleared and logged; `~/scripts/audio-mute` recorded the marker, stayed muted until toggled back, then removed the marker.

## Repeat occurrence (2026-12-30, live)

- Symptom matched: YouTube playing in Chrome with no audio; `pactl list sinks`
  showed default `alc897_dual_output` `Mute: yes` at 100%, Chrome sink input
  `685941` uncorked/unmuted at 80% on sink 41, Spotify playing on
  `spotify_cable` (sink 40).
- The autofix service was healthy (`audio-autofix.service` active since the
  2026-12-27 boot) but silent because
  `/run/user/1000/audio-mute/intentional-default-sink-mute` existed, born
  17:34:27 that day, and the journal showed `audio-mute` logging `🔊 Muted` at
  the same second. The mute was a deliberate `audio-mute` toggle (Super+M /
  XF86AudioMute), so the watcher correctly honored the intent marker instead
  of unmuting.
- Remedy: `pactl set-sink-mute alc897_dual_output 0`, removed the marker,
  `fix-audio --check` reported the default sink at 100% unmuted with the
  Chrome stream audible. User confirmed sound.
- Diagnostic nuance: when the sink is muted *and* the intent marker exists,
  check the marker mtime against `journalctl --user | grep '🔊 Muted'` before
  assuming an accidental mute; a recent match means the desktop mute key was
  pressed, not drift. Otherwise `~/scripts/audio-mute` or
  `~/scripts/fix-audio` restores state without the 17:34-style surprise.

## Limits

- The event that muted the default sink was not identified. Volume/mute persistence after reboot remains unverified.
- Third-party mixers that mute the default sink without the audio-mute marker are treated as accidental; suspend the service for those intentional mutes.

## Learning record

- Linked finding: `local-audio-sink-mute`.
- Status: `verified_fix`; confidence: confirmed; verification scope: runtime.
- New diagnostic nuance: when Spotify uses `spotify_cable` and bypasses the default sink, audible Spotify does not prove the default sink is unmuted; inspect Chrome's routed sink explicitly.
