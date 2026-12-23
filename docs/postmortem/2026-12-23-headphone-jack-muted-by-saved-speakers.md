# Headphones silent after reboot: ALC897 front switch muted by saved "speakers" state

**Incident date:** 2026-12-23
**Severity:** Low — local workstation playback only
**Status:** Resolved (physical listening pending)

## Summary

After the 14:21 reboot, `mpv` played an OBS recording with a healthy audio track
through PipeWire, but the front headphone jack was silent. The recording itself
was not silent; the ALC897 `Front` playback switch was off because the saved
dual-jack output state was `speakers`.

## Impact

Front headphones produced no sound for every player routed to
`alc897_dual_output`, including mpv. Rear speakers were unaffected.

## Detection and evidence

- `ffmpeg -af volumedetect` on
  `/mnt/usb-8tb/obs/2026-12-23 14-44-10.mp4`: `mean_volume: -25.6 dB`,
  `max_volume: -4.0 dB`, so the file carries real audio.
- `pactl list sink-inputs` during mpv playback showed mpv on sink 41
  (`alc897_dual_output`), not corked, not muted, volume 130%.
- `wpctl status` showed `alc897_dual_front_playback` writing to
  `ALC897 Analog:playback_AUX0`; the hardware sink
  `alsa_output.pci-0000_30_00.6.pro-output-0` was RUNNING.
- `amixer -c 3 contents` showed `Front Playback Switch` `values=off,off` while
  `Surround Playback Switch` was `on,on`.
- `~/.local/state/dual-jack-output` contained `speakers` (written 2026-12-22
  11:29), and `~/.local/state/wireplumber/default-profile`/default sink were
  otherwise healthy.

## Root cause

`ubuntu-start` called `set-dual-jack-audio --restore-hardware-gain`, which
restores the saved output choice. The saved choice was `speakers`, so every
login muted the `Front` control that feeds the front/top headphone jack while
leaving `Surround` (rear green jack) on. Routing was correct; the ALSA mixer
switch was the only break.

## Resolution

- `scripts/executable_set-dual-jack-audio` gained an explicit
  `--output both|headphones|speakers` mode that applies the selection and saves
  it, leaving the plain run's saved-state restore intact.
- `scripts/executable_ubuntu-start` now calls
  `set-dual-jack-audio --output both --restore-hardware-gain`, so a launch
  always enables front headphones plus rear aux, matching the standing
  preference, while interactive toggling still works until the next launch.

## Verification

- `python3 -m unittest discover -s tests -p test_dual_jack_audio.py`: 16/16 OK,
  including new explicit-output, both-jacks and unknown-value cases.
- `bash tests/test_ubuntu_start.sh`: exit 0, asserting the startup hook passes
  `--output both --restore-hardware-gain`.
- Live: `./scripts/executable_set-dual-jack-audio --output both` printed
  `Audio output: both`, wrote `both`, and `amixer -c 3 cget` for numid 2 and 4
  returned `on,on`.
- Pending: audible confirmation from the captain that headphones now play.

## Follow-up

- If a future launch is silent again, check `--output` first; the toggle and the
  saved state file can still mute one jack deliberately.
- `docs/audio/README.md` documents the launch override.

**Rerun by hand:** `~/scripts/set-dual-jack-audio --output both`
