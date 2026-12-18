# Chrome YouTube static on front headphone jack

## Symptom

- YouTube playing in Chrome through the front headphone jack (mode
  `~/.local/state/dual-jack-output` = `headphones`, ALSA `Front` enabled,
  `Surround` off) had heavy static; user reported only a little static on the
  other jack.

## Lookup before remediation

- Queries: `pipewire out of buffers static crackle`,
  `Chrome audio static front jack`.
- Matches: `local-audio-sink-mute` (not applicable: default sink
  `alc897_dual_output` was unmuted at 100%). No reviewed finding covers
  pipewire-pulse buffer starvation; related unreviewed history is
  `docs/postmortem/2026-12-12-xqc-mkv-audio-static-mpv.md`.
- Applicability decision: prior analysis showed pipewire-pulse
  `out of buffers` starvation tracks small client buffers, not the dual-jack
  loopback; Chrome defaults to low-latency Pulse requests, so the same class
  was the leading candidate, with front-port hardware/cable not excluded.

## Evidence (2026-12-18, live)

- Default sink `alc897_dual_output` unmuted, 100%; hardware `Master` 95%
  (-3 dB), `Front` 100% (0 dB), `Surround` off.
- `pipewire-pulse` journal: 1850 `out of buffers on port 0 2` events since
  boot (2026-12-12 18:33), still recurring every few seconds during playback.
- `pw-top` before fix: hardware node `alsa_output.pci-0000_30_00.6.pro-output-0`
  running quantum 256 (ALSA period size 1024) with ERR counter 29375, virtual
  `alc897_dual_output` ERR 2742, Chrome quantum 1024 ERR 17.
- `pw-top` also showed persistent 44.1 kHz `pw-cat`/`parec` monitor streams
  (cava/volume visualizers) on the same graph.

## Current status

- Pending user listening test. Added drop-in
  `~/.config/pipewire/pipewire-pulse.conf.d/40-buffer-latency.conf` (tracked at
  `dot_config/pipewire/pipewire-pulse.conf.d/40-buffer-latency.conf`) setting
  `default.clock.min-quantum = 1024` and `pulse.min.req/min.frag/min.quantum =
  1024/48000`, then restarted `pipewire-pulse`.
- Restart dropped Chrome's audio stream; user needs to reopen/play YouTube and
  report whether static is gone.
- If static persists on the front jack only, next check is hardware/cable and
  the ALC897 retask firmware path.

## Next steps

- Compare post-fix `pw-top` ERR deltas and `out of buffers` rate during Chrome
  playback.
- If confirmed fixed, record cause/resolution and wire the drop-in into
  `docs/audio/README.md`; otherwise test the front jack path.
