# Raise volmix Master gain ceiling to 300%

## Goal

Master slider stays 0-100 display with 50% unity, but the top of the slider
now reaches 300% PipeWire sink gain instead of 200%, matching the i3blocks
volume block. Application columns keep their 0-100% stream gain.

## Mapping

- Display 0-50 maps to gain 0-100 (2 gain points per slider point).
- Display 50-100 maps to gain 100-300 (4 gain points per slider point).
- Inverse: gain 0-100 -> gain/2; gain 100-300 -> 50 + (gain-100)/4.

## Scope

- `scripts/executable_volmix`: `SINK_MAX`, `sink_volume`, new `slider_from_gain`,
  Master row construction.
- `dot_config/i3blocks/scripts/executable_volume`: `SINK_MAX`, slider/gain
  helpers, scroll step in slider space, display inverse.
- `tests/test_volmix.py`: expectations for the new mapping.
- `docs/audio/README.md`, `docs/smoke-tests.md`: mapping text.

No change to app columns, jack switching, or state file format.

## Risks

- Gain above 200% clips loud source material before the DAC, so the 100% end is
  only clean for material with headroom. Unity stays at 50% and apps are
  unchanged.
- Above-unity steps double in gain (20 gain points per 5 slider points); this is
  intentional so the slider remains linear in perceived position.

## Verification

- `python3 -m unittest tests/test_volmix.py`
- `python3 -m py_compile scripts/executable_volmix`
- `bash -n dot_config/i3blocks/scripts/executable_volume`
- Installed copy checks after `refresh-config`: `cmp -s ~/scripts/volmix scripts/executable_volmix`
  and the i3blocks script path.
- Live: `pactl get-sink-volume` after a volmix change, and the bar block
  showing the same percentage.

## Rollback

Revert the focused commit; re-copy the prior installed scripts.

## Live findings (2026-12-21)

- Static at Master 85 and Spotify was software-gain clipping, not the
  loopback/DSP path: slider 85 mapped to 240% sink gain (+21.6 dB) on top of
  an 85% Spotify stream. Measured sink state showed `aux0: 111411 / 170% /
  13.83 dB` before the test.
- ALSA had 23 dB unused headroom: `Master` sat at raw 56 (−23.25 dB) while
  `Front`/`Surround` were unity (87). Raising hardware Master to 87 is clean
  gain, so loudness now comes from hardware and software stays near or below
  unity. User confirmed Master 60 with Spotify 70 sounds clean.
- Persisted the headroom: new `--restore-hardware-gain` flag sets Master 87
  without touching desktop volume and still restores the saved jack; `ubs`
  now runs it at login because ALSA resets Master to raw 56 on boot.
- Display inverse is floored (`gain // 2`, `50 + (gain-100) // 4`) so volmix
  and the block agree exactly; 250% gain shows 87% on both.

## Final verification

- `python3 -m unittest tests.test_volmix tests.test_dual_jack_audio` — 37
  tests OK.
- `python3 -m pytest tests/test_i3blocks_volume.py` — 7 passed, 18 subtests.
- `python3 -m py_compile scripts/executable_volmix`; `bash -n` on both scripts.
- Installed copies match source after `chezmoi apply` / scoped install:
  volmix, set-dual-jack-audio, ubuntu-start (mode 775), i3blocks volume.
- Live: `pactl get-sink-volume` → 41%, `amixer sget Master` → 87 / 0 dB;
  volmix Master 20% matches block `🔊20`.

## Postmortem lookup record

- Query: `postmortem_memory.py search "static distortion high software gain audio clipping"`, then
  `"ALC897 hardware Master volume quiet"`, `"pipewire sink gain clipping 200%"`,
  `"volume slider mapping 2x gain"`.
- Matches considered: `local-audio-sink-mute` (verified_fix) — not applicable,
  that is mute and routing, and mute state read clean; `local-mpv-nonlinear-speech-volume`
  (verified_fix) — not applicable, fixed speech gain for a separate mpv path;
  `local-pipewire-muted-capture-stream` — not applicable, capture-side mute.
- No match covered audible clipping from software sink gain above unity with
  hardware mixer headroom available, so the remedy was derived from a fresh
  reproducer (slider toward unity removes the static) and live mixer readings.
- Pre-remediation evidence: `pactl get-sink-volume` hardware sink showed 170% /
  13.83 dB at the time of the report; `amixer -c 3 sget Master` showed raw 56
  (−23.25 dB) with `Front`/`Surround` at unity.

## Postmortem learning record

- Report: `docs/postmortem/2026-12-21-software-gain-clipping-static.md`,
  SHA-256 `fde8a45986388beff1b79dde1a880ebeaea486a6103689bbe4262f6580255ca9`.
- New finding: `local-software-gain-clipping-static` (`verified_fix`, confidence
  `confirmed`, scope `runtime`) in
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`.
- Tracked edits: ledger report + finding entries in `sources.json`, reference
  section, and the report file itself.
- Targeted check:
  `python3 dot_agents/skills/postmortem-memory/scripts/postmortem_memory.py check --postmortem <report>` → `errors: []`,
  hash and alias registered, no unregistered aliases.
- Retrieval re-check returns the new finding as the top match.
- Whole-corpus `python3 -B tests/test_postmortem_memory.py` still fails one
  pre-existing case because the ledger roots point at nonexistent
  `/home/example/...` paths on this host; unrelated to this change.
