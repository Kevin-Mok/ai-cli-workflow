# Restore ALC897 front and rear audio

Check that the front headphone jack and rear green speaker jack receive stereo audio together, then look for buffer errors or intermittent jack detection.

- [x] Capture the initial worktree status and preserve existing audio configuration edits.
- [x] Inspect the live PipeWire routes, mixer, pin overrides and logs.
- [x] Play a four-channel tone with separate front, rear and simultaneous sections. Native PipeWire monitoring confirmed the front and rear channel pairs independently.
- [x] Compare ordinary stereo and the Spotify loopback with the native monitor.
- [x] Confirm the channel-specific test is audible and steady at both jacks.

The Realtek codec already has the dual-jack override and a four-channel PipeWire profile. Keep that topology and the Spotify virtual mic. The analog output, Master, Front and Surround were unmuted. Master started at raw 56 (−23.25 dB) and PipeWire at 71%. A read-only jack control snapshot saw a rear plug and did not see a front plug. Physical listening is required to verify either jack. Restore Master to raw 56 if a trial gain change is unwanted.

Lookup `PipeWire silent front headphone rear line out dual jack` surfaced the reviewed mute fix. The live mute checks ruled it out. The November dual-jack report identified restricted desktop access and supplied the existing channel mapping. Three earlier converter buffer warnings did not identify an affected jack. During the short stereo checks the physical node's error count stayed at 12 and no new audio journal messages appeared.

## Outcome

- [x] Ordinary stereo sent directly to the hardware reached only AUX0/AUX1. The existing Spotify cable reached both pairs.
- [x] Installed the saved drop-in as `~/.config/pipewire/pipewire-pulse.conf.d/60-alc897-dual-output.conf` and selected `alc897_dual_output` as default. The PulseAudio-compatible service restarted successfully and loaded both routes. The existing Spotify sink and virtual mic were present.
- [x] After restart, 110 consecutive 100 ms windows of ordinary playback had signal on all four channels. The user heard both jacks steadily during the earlier channel-specific listening test.
- [x] Chrome had an active, unmuted stream. Removed software attenuation from the dual output and its physical sink. Restored hardware Master to raw 67 (−15 dB). The user confirmed Disney+ audio at the rear.
- [ ] Independently confirm Disney+ at the front jack with headphones connected. A later jack-status read reported the rear connected and front disconnected. The historical dropout has not been reproduced at a physical jack.

During a short Disney+ sample, the analog output's PipeWire error count remained at 25 and Chrome's increased from 17 to 19. The two new loopbacks stayed at zero. These counters alone cannot attribute the earlier intermittent front-jack silence. Save this as `fix(audio): mirror stereo to both analog jacks`; no additional live changes after the user's halt request.

Use `pactl get-default-sink` to check routing. For rollback, remove the saved drop-in from the live config directory and restart the user `pipewire-pulse` service, then select `alsa_output.pci-0000_30_00.6.pro-output-0`. The earlier physical volume was 71% and the hardware Master was raw 56. A fresh login has not been tested.

## December 7 headphone volume

Both jacks were quiet with headphones at roughly 90%. The live default was
at 88% (−3.33 dB), and the shared ALSA Master was raw 67 (−15 dB). Lowered the
default sink to 50% before setting Master to raw 87. Fresh reads confirmed
0 dB Master, unity on both DACs, and the same dual-output default. The user
confirmed the listening level was comfortable. A later read still showed
unity. Reboot persistence remains unverified. The gain remedy and rollback
are in [the audio recovery guide](../docs/audio/README.md).

The delivery branch replays the original routing commit `c4d4579` as
`63cd2d4` atop upstream main, followed by this gain documentation. The
scope helper found no parsed write records. The recorded writes and original
commit identify the audio files directly. Unrelated dirty files and local
commits stay in the original checkout. The postmortem ledger check uses the
registered source path after comparing its bytes with the delivery copy.

## Executable gain recovery

The saved PipeWire drop-in provides the front/rear channel mapping. The
`set-dual-jack-audio --restore-headphone-gain` option replays the proven gain
change on demand. It verifies the selected PipeWire output before lowering
desktop volume to 50% and setting hardware Master to raw 87. Normal startup
uses the existing unmute-only behavior. The new tests initially failed on the
unknown flag and then passed, checking call order and the unrelated-sink
guard. The user previously verified the equivalent live commands by listening.
