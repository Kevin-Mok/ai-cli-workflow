# Fix low front headphone volume

Continue in the linux-config repository. The user reports that the PC's front 3.5 mm headphone jack sounds only moderately loud in both Spotify and YouTube even at 100%. Diagnose and fix that path, then verify with the same headphones and clip. Mixer settings were inspected and left as found. No listening comparison or fix has been performed.

## Evidence

- Live read-only diagnostics showed Spotify and Chrome at 100%, the physical PipeWire output at 94%, and ALSA Master at −15 dB. The live front-pin route was confirmed from `/proc/asound/card2/codec#0` (pin 0x1b through mixer 0x0d to DAC 0x03). That DAC read 0x43 per channel against unity at 0x57, with 0.75 dB steps, confirming the 15 dB hardware attenuation.
- [Prior dual-jack diagnostics](../postmortem/2026-11-02-dual-jack-diagnostics.md) documents the working front and rear topology, jack override, and scoped read-only desktop access when the sandbox cannot connect.
- [Spotify routing config](../../dot_config/pipewire/pipewire-pulse.conf.d/55-spotify-headphone-monitor.conf) sends Spotify to both stereo pairs in Pro Audio mode. [The dual-jack restore helper](../../scripts/executable_set-dual-jack-audio) un-mutes the paths and deliberately preserves volume. Keep the dual-jack and Spotify routing working.

## Next check

Re-read ALSA Master with `amixer -c Generic_1 sget Master` and confirm that `Generic_1` is still the ALC897. Lower player volume before making changes. With the same clip playing, try `amixer -c Generic_1 sset Master 6dB+`, which should move the observed −15 dB to −9 dB. Read the resulting mixer value and get the user's listening confirmation. If the original value is still raw 67, `amixer -c Generic_1 sset Master 67` restores it. Master can affect both jacks.

If the front remains weak, compare the same headphones and clip on both jacks at a safe volume. The current override gives the front pin a line-out role. Its effect on usable headphone gain is still a hypothesis. Treat a confirmed mixer adjustment and a possible pin-role change as separate changes. If a setting needs to persist, identify what restores it across login or reboot and verify the fix through that path. Avoid a profile switch or a service restart as the first test.

## Suggested skills

- `superpowers:systematic-debugging` for the reversible listening comparison and root-cause verification.
- `postmortem-memory` for prior ALC897, mixer, and sandbox diagnostics and any new incident evidence.
- `superpowers:verification-before-completion` for checking the live mixer, physical output, and persistence if changed.
