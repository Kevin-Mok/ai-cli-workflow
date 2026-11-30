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

## Recurrence

The user then reported alternating clear audio, dropouts, and variable quality.
The saved Krisp finding applies only to the initial improvement. Desktop Spotify
and Discord still used the same cable and mic. Discord's popover confirmed that
Krisp was off, but the Custom profile still showed Standard noise suppression,
automatic input sensitivity, and echo cancellation. Compare a fresh paired local
probe and test the sender's Studio input profile, which Discord describes as an
open mic without processing.

The fresh probe collected 30.04 seconds at each local endpoint. There were no
100 ms blocks below −60 dBFS. The monitor ranged from −40.9 to −11.4 dBFS RMS
and the virtual mic from −45.0 to −14.8 dBFS. This verifies the local route
during the sample. It does not measure network delivery or establish when a
listener heard the dropouts.

Changed the sending account from Custom to Studio. The client showed Studio
selected after the change. Discord's capture remained active and unmuted on
the same virtual mic. Check received music through quiet and loud passages
before calling the recurrence resolved. Restore Custom to undo this change.
