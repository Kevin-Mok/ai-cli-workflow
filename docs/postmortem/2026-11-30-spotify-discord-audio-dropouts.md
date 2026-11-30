# Spotify music cuts in and out in Discord

The user heard intermittent dropouts while sharing Spotify through the virtual
microphone in the Discord desktop client. Compare local signal continuity with
the call before changing the voice settings.

The lookup `spotify discord intermittent static cut out dropout Firefox voice
activity` surfaced the known missing-playback incident. It does not fit the
current route. Desktop Spotify is actively feeding Spotify Cable, and Discord's
unmuted VoiceEngine capture is attached to Spotify Virtual Mic. The earlier
[intermittent static incident](/home/kevin/coding/virtual-mic/docs/postmortem/2026-11-25-spotify-discord-intermittent-static.md)
supports measuring the local path before testing voice processing. Its gain
control finding is unconfirmed for the current client.

An initial probe preflight exited 1 on an unused import from `subprocess`. It
did not open recording streams. The follow-up will collect levels with the
standard `Popen.communicate` interface and no audio files.

The paired read-only probe captured 18.09 seconds on each bridge endpoint.
The cable monitor ranged from −41.5 to −11.9 dBFS RMS per 100 ms. The virtual
mic ranged from −44.8 to −15.2 dBFS. Neither had any 100 ms block below −60
dBFS or any clipped sample. PipeWire error counts stayed flat once the probes
were attached. This sample did not reproduce a dropout in the local bridge.

The native Discord voice popover showed Krisp enabled on the sending account.
Disabled only Krisp as a single-variable test because it can remove non-voice
audio. Verified the switch was off and Spotify playback and Discord capture
were still on the same unmuted cable and mic. The user then confirmed that
Spotify played correctly in Discord. The check covers that call. It did not
measure the outbound bitrate or test a reconnect.
