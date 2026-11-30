# Discord reports no input from the Spotify virtual microphone

Discord reported error 3002 while Spotify was playing and Spotify Virtual Mic
was selected. The impact was silent music in the voice channel. Inspect the
live playback and recording routes before changing the audio graph.

The lookup `spotify virtual mic discord PipeWire 3002` returned
`local-pipewire-remap-silent-monitor-fallback` and
`local-pipewire-muted-capture-stream`. Both are candidates pending a live route
and signal check. The initial restricted `pactl` and `wpctl` probes could not
connect. This matches the [previous desktop access incident](2026-11-28-spotify-mic-desktop-access.md).
Inspect the user's PipeWire session through a scoped host probe.

The host probe found Spotify playing to the analog sink while the cable was
idle. Three unmuted Chrome recording streams were already attached to the
virtual mic. A two-second sample from that mic contained 192,000 zero samples.
Moving Spotify's desktop stream to the cable succeeded and left system defaults
and Chrome playback on their original devices. Firefox also opened an existing
cable route during this window. The first post-move probe received no frames
within its deadline, so signal recovery still requires a fresh measurement.

The user switched Spotify playback to Firefox and confirmed Discord audio was
working. Spotify's desktop stream had exited by the follow-up, leaving Firefox
as the sole cable input. Fresh two-second probes each read 192,000 samples and
reported nonzero peaks at the monitor (12,898) and the named mic (12,420).
Chrome still captured the named source. Neither the muted-capture finding nor
the silent-remap fallback applied. The failure was missing playback on the
cable. The temporary desktop Spotify move did not establish a working signal
before the user switched players. The working Firefox route and the system
defaults were preserved without a service restart or managed config change.

For the follow-up bitrate check, browser automation exposed no connected
surface. Chrome's desktop launch did not identify a diagnostics window, and an
X11 fallback hit shell parsing on an unquoted pattern. A quoted retry reached
the existing Chrome window, but navigation was never confirmed. The channel's
saved bitrate and the call's outbound bitrate remain unmeasured. Use the voice
channel's Bitrate slider and Chrome's WebRTC diagnostics to check them when the
diagnostics surface is available.
