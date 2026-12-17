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

## Limits

- The event that muted the default sink was not identified. Volume/mute persistence after reboot remains unverified.

## Learning record

- Linked finding: `local-audio-sink-mute`.
- Status: `verified_fix`; confidence: confirmed; verification scope: runtime.
- New diagnostic nuance: when Spotify uses `spotify_cable` and bypasses the default sink, audible Spotify does not prove the default sink is unmuted; inspect Chrome's routed sink explicitly.
