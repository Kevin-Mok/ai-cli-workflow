# Low front headphone volume

This report tracks the front 3.5 mm jack volume on the ALC897 and the reversible mixer comparison.

Spotify and YouTube sounded only moderately loud at high volume. The handoff records a prior ALSA Master reading of −15 dB and confirms the same attenuation at the front DAC. With the first adjustment to −9 dB, the user still reported only moderate loudness on Spotify at 100%.

The supplied handoff path omitted `docs/`. The first read exited with `No such file or directory`. Git status and a read-only file lookup located the handoff under `docs/handoffs/`. The sandboxed ALSA probe rejected `Generic_1` even though `/proc/asound/cards` listed it, and a sandboxed system-bus probe hit `Operation not permitted`. The lookup `ALC897 ALSA front headphone jack Master dual-jack` returned unrelated reviewed findings. The [November dual-jack diagnostics](2026-11-02-dual-jack-diagnostics.md) document the applicable workaround. Scoped access recovered both desktop audio and the service-status read.

## Live comparison

`aplay -l` confirmed that `Generic_1` was the ALC897. Master read raw 67 (−15 dB) and front DAC 0x03 read 0x43 on both channels. The physical playback sink was at 97% before the test. It was lowered to 35% first, then `amixer -c Generic_1 sset Master 6dB+` moved Master to raw 75 (−9 dB) and both front DAC channels to 0x4b. A separate read confirmed that the mixer stayed at −9 dB and that both Spotify monitor streams still reached the physical four-channel sink. The test changed no audio profile or pin assignment and restarted no services.

## Follow-up

During the user's Spotify playback, the Spotify stream, virtual cable, both monitors, and physical output were at 100% (0 dB). ALSA Master and the front DAC still applied 9 dB of attenuation. The physical sink was lowered to 70% (−9.29 dB) before setting Master to raw 87 (0 dB), making the initial listening level approximately the same. A fresh mixer read confirmed 0 dB, both front DAC channels read 0x57 (unity), and the Spotify input and both monitor routes remained connected.

With hardware at unity, the user confirmed YouTube sounded good at 40% while Spotify was still only moderately loud at 100%. A six-second `ffmpeg` meter read on `spotify_cable.monitor` reported −26.4 dBFS mean and −16.7 dBFS peak before the headphone route. The only input to that cable was Spotify. The meter wrote no audio file. Spotify's normalization setting could not be established from local preferences.

The new live test applied +6 dB only to `spotify_monitor_playback_0` (front AUX0/AUX1). The rear monitor, Spotify input, and virtual cable still read 0 dB. For rollback, return the front monitor sink input to 100% using its current PipeWire sink-input ID. The adjustment was applied only to the live stream and its persistence is unverified. A louder track can clip with fixed gain. Listening confirmation is pending. Spotify's built-in Loud normalization setting is an app-level option with limiting where available.

To restore the original hardware level, set ALSA Master to raw 67, then adjust desktop volume as needed. `alsa-restore.service` was active and configured to save on clean shutdown and restore at boot. The state file was last observed at raw 63, so reboot behavior for the new hardware gain remains unverified. The hardware mixer change affects both jacks.
