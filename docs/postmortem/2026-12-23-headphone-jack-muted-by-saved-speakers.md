# Headphones and rear aux silent after reboot: ALC897 front switch muted plus a wedged audio stack

**Incident date:** 2026-12-23
**Severity:** Low — local workstation playback only
**Status:** Resolved (both jacks confirmed by the captain)

## Summary

After the 14:21 reboot, `mpv` and Spotify reported healthy PipeWire outputs but
both analog jacks were silent. Two independent faults overlapped:

1. The ALC897 `Front` playback switch was off, because the saved dual-jack
   output state was `speakers`, which the login hook restored.
2. The audio stack was wedged from boot: PipeWire logged
   `'hw:3,0': playback open failed: Device or resource busy`, and afterwards the
   DAC clocked and carried real samples while nothing reached the jacks.

Unmuting `Front` alone did not restore sound; only stopping the user audio
stack, pushing a raw tone to the codec, and restarting it did.

## Impact

Every player routed to `alc897_dual_output` and every Spotify path through
`spotify_cable` was inaudible while clients reported normal playback.

## Detection and evidence

- `ffmpeg -af volumedetect` on the OBS recording
  `/mnt/usb-8tb/obs/2026-12-23 14-44-10.mp4`: `mean_volume: -25.6 dB`,
  `max_volume: -4.0 dB`, so the media was not silent.
- `pactl list sink-inputs` during mpv playback: mpv on sink 41
  (`alc897_dual_output`), not corked, not muted, 130%.
- `amixer -c 3 contents`: `Front Playback Switch` `off,off` while
  `Surround Playback Switch` was `on,on`; `~/.local/state/dual-jack-output`
  said `speakers`.
- After unmuting `Front`, both switches read `on,on`, yet listening was still
  silent, so a second fault had to exist.
- `pw-record --target spotify_cable.monitor`: `mean -38.7 dB`, `max -11.9 dB`;
  `pw-record --target alsa_output.pci-0000_30_00.6.pro-output-0.monitor`:
  `mean -40.3 dB`, `max -8.8 dB`; Spotify sink input 1047 unmuted at 68%.
- `/proc/asound/card3/pcm0p/sub0/status` advanced `hw_ptr` ~96k frames in 2 s
  with ~34 ms delay, and `/proc/asound/card3/codec#0` showed pins `0x14` and
  `0x1b` at `Amp-Out vals: [0x00 0x00]`, `Pin-ctls: 0x40: OUT`.
- `journalctl --user -u pipewire --since 14:20`: two
  `'hw:3,0': playback open failed: Device or resource busy` lines and node
  `alsa_output...pro-output-0-103 suspended -> error (Start error: ...)`.
- Repair: `systemctl --user stop pipewire-pulse pipewire wireplumber`, a 15 s
  raw `aplay -D plughw:3,0` 4-channel tone (exit 0), then restart. New hardware
  sink id 133 appeared, Chrome and Spotify became audible, and the captain
  confirmed both jacks.

## Root cause

- Headphone half: login restored the saved `speakers` choice and muted `Front`.
- Both-jacks half: the codec/device never opened cleanly at boot after the
  device-busy failures, leaving a starved PCM that accepted data without driving
  the analog pins. A codec poke plus an audio-stack restart reinitialized it.

## Resolution

- `scripts/executable_set-dual-jack-audio` gained
  `--output both|headphones|speakers`, and `scripts/executable_ubuntu-start`
  now calls `--output both --restore-hardware-gain`, so a launch always enables
  front headphones plus rear aux.
- New rerunnable repair
  `fix-alc897-audio-wedge.sh`: detects the ALC897 card, stops the user audio
  stack, pokes the codec with a 1 s raw tone on `plughw:<card>,0`, restarts the
  stack, waits for the pro-audio sink, and unmutes the two jack switches.
  `--check` reports the boot device-busy signature without touching audio; the
  default action repairs, because `journalctl --since boot` stopped returning
  the original device-busy lines after the service restart and a log-gated
  default refused to act.

## Verification

- `python3 -m unittest discover -s tests -p test_dual_jack_audio.py`: 16/16 OK.
- `bash tests/test_ubuntu_start.sh`: exit 0, asserts
  `--output both --restore-hardware-gain`.
- Live stack repair: raw `aplay` exit 0, `pipewire`, `pipewire-pulse` and
  `wireplumber` all active after restart, hardware sink present, both switches
  `on,on`; captain reported rear aux and then both jacks working.
- Registered fix rerun after the rewrite: default action exit 0, services
  active, pro-audio sink id 131 present, both switches `on,on`; `--check`
  exited 0 reporting no boot signature.

## Follow-up

- If jacks go silent again with signal visible at the DAC monitor, run the
  wedge repair before touching the mixer.
- Login-time output is forced to both; a saved single-jack choice still
  applies only to manual helper runs until the next launch.

**Rerun by hand:** `~/scripts/set-dual-jack-audio --output both` for the mixer half;
the wedge repair is `python3 ~/.agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py
fix-run local-alc897-boot-audio-wedge`.
