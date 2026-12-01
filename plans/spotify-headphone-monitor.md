# Persist Spotify headphone monitoring

Keep Spotify on the existing cable for Discord and copy its stereo signal to both jack pairs on the Realtek motherboard. The saved WirePlumber profile is Pro Audio. The original checkout contains unrelated work, so delivery uses a clean worktree based on origin/main.

- [x] Confirm the session-only connections disappear with the audio server.
- [x] Define the two stereo pairs in the desktop audio configuration.
- [x] Restart the Pulse service and verify all eight capture/playback links, the default output and the virtual mic.
- [x] Deliver the scoped config and checks together.

Use explicit node targets and disable fallback to avoid connecting the cable to itself if hardware is absent. Roll back by removing the monitoring drop-in and restarting the user pipewire-pulse service. This briefly interrupts playback.

## Verification and delivery

The live regression first failed on the missing capture link. After scoped chezmoi installation and Pulse restarts, `bash tests/test_spotify_headphone_links.sh` passed on the real Spotify stream, virtual mic and both stereo pairs. All installed files matched source. The isolated virtual-mic test passed across two Pulse starts. The motherboard and Blue Snowball remained defaults. Twenty unrelated chezmoi targets were pending, so only audio files were applied. See the dated audio incident for the initial WirePlumber restart recovery.

Play a track after login, select Spotify Virtual Mic in Discord and listen at each jack and a second account. These listening checks and a full reboot remain outstanding. Remove the Spotify-specific WirePlumber files along with the monitoring drop-in for rollback, then restart the user audio services.

Delivery milestone: `fix(audio): persist Spotify monitoring on both headphone jacks`.

After Discord reconnected, its unmuted WebRTC recording stream selected the named mic and the user confirmed virtual-mic playback. A simultaneous three-second native PipeWire capture during Spotify playback measured left/right peaks of 4055/4036 on the virtual mic and 4055/4036 on each motherboard stereo pair. Front, Surround and Master mixer switches were on.
