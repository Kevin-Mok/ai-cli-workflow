# DND and automatic audio

Use the existing desktop pause state for direct event audio as well as daemon-triggered notification playback.

## local-dnd-direct-event-audio

- **status**: verified_fix
- **symptoms**: ['i3blocks DND pauses notifications but direct Codex TTS still plays.']
- **applicability**: Shared notification players invoked both by Dunst and direct Codex event hooks.
- **diagnostics**: ['Trace the block to dunstctl set-paused, then trace event-play directly to the shared player without a pause check.']
- **confidence**: confirmed
- **remedy**: Query Dunst pause with a bounded timeout before automatic audio, after the playback lock and before each stage. Explicit previews bypass DND; unavailable Dunst retains previous audio behavior.
- **verification**: Expected RED3; GREEN DND6, sound89, question12 and private Dunst1; typecheck0. Installed live Dunst pause/resume probe with silent player passed; source/live bytes equal and original pause restored.
- **verification_scope**: runtime
- **limitations**: Already playing audio may finish; natural incoming event and listening remain manual. Full refresh stopped on unrelated Kitty drift; targeted helper apply succeeded.
- **Report**: [DND TTS](../../../../docs/postmortem/2026-10-22-dnd-tts.md)

## local-vesktop-native-chime-in-silent-mode

- **status**: verified_workaround
- **symptoms**: The left i3 notification block shows Silent while Discord can still play a native message chime.
- **applicability**: Vesktop or Discord with Dunst popups, the shared notification player and the i3 Silent marker.
- **diagnostics**: Verify the bar, Dunst and the shared player first. Inspect app identity and media role without capturing message contents. Check both message-sound switches in each running client.
- **confidence**: confirmed
- **remedy**: Turn off the app's New Message sounds when the user wants shared spoken alerts. Keep desktop notifications enabled so matching popups reach the shared player.
- **verification**: Both sound switches were verified off after reopening Vesktop settings and were off in official Discord. The synthetic Vesktop DM reached Dunst in Silent without an observed mpv stream. The DND and notification suites passed 17 and 113 tests respectively.
- **verification_scope**: workaround
- **limitations**: A generic Playback stream supplies no chime-only selector. The synthetic probe does not exercise the native chime. A real new Discord message and listening were not observed.
- **Report**: [Discord Silent mode](../../../../docs/postmortem/2026-12-03-discord-notification-silent-mode.md)

## local-pipewire-stream-server-mute

- **status**: verified_fix
- **symptoms**: mpv shows a selected audio track and an open PipeWire AO but plays silently while mpv itself reports no muted state.
- **applicability**: Any PipeWire client whose stream is muted at the sink-input layer while the client shows normal output state.
- **diagnostics**: ['Measure the delivered media levels with ffmpeg volumedetect before suspecting the download.', 'List pactl sink-inputs for the client and check the server-level Mute and Corked flags.']
- **confidence**: supported
- **remedy**: Unmute the specific sink-input with pactl set-sink-input-mute <id> 0, then uncork the paused client; re-inspect for Mute: no. The reusable fix-audio helper reports the whole chain and applies this by default; --check reports only.
- **verification**: Both playlist MKVs measured mean about -25 dB with max about -5.8 dB. The running mpv sink-input 100010 showed Mute: yes and Corked: yes; after pactl set-sink-input-mute 100010 0 it reported Mute: no. fix-audio live check: a deliberately muted opencode stream was flagged by --check (exit 1), restored by default mode (exit 0), and a final --check passed clean.
- **verification_scope**: runtime
- **limitations**: The origin of the server-level mute was not identified; recurrence needs wireplumber stream-state inspection. Download verification proves stream presence, not audibility.
- **Report**: [mpv stream server mute](../../../../docs/postmortem/2026-12-12-mpv-stream-server-mute.md) (SHA-256 `86aacb292757`; updated with the fix-audio follow-up)

## local-bluetooth-sink-parked-app-stream

- **status**: verified_fix
- **symptoms**: ['A Bluetooth speaker reports connected and is the default sink, but no application audio comes out of it.', 'The volume block middle click only swaps the two jack outputs, so the speaker cannot be chosen from the bar.']
- **applicability**: PipeWire desktop with a bluez_output A2DP sink and per-app sinks such as spotify_cable; the default-sink switch alone does not re-route new or pinned app streams.
- **diagnostics**: ['Compare pactl get-default-sink with pactl list short sink-inputs and find which sink each real stream is on.', 'Play a known wav with paplay -d <bluez sink> to separate a broken speaker link from app routing; a loopback-free RUNNING sink proves the path.', 'Exclude module-loopback sink inputs before moving anything, or the dual-jack mapping breaks.']
- **confidence**: confirmed
- **remedy**: Move the real stream with pactl move-sink-input <index> <bluez sink>, or run set-dual-jack-audio --cycle-output, which walks speakers, headphones, the connected Bluetooth sink and back, sets the default sink and moves every real app stream while leaving loopbacks in place.
- **verification**: RED cycle tests failed with "Unknown option"; GREEN 29 tests and 28 subtests passed. Live: three --cycle-output runs printed speakers, headphones, bluetooth; the default sink followed and the Spotify stream index moved back to the Boom 2 sink, which then read RUNNING.
- **verification_scope**: runtime
- **limitations**: Delivery (RUNNING sink plus moved stream) is proven, listening was not confirmed. Bluetooth is not persisted as a saved output; a disconnected speaker falls back. The retry noise while the speaker is off is expected and unchanged.
- **Report**: [Boom 2 connected but silent](../../../../docs/postmortem/2027-01-02-boom2-connected-silent-routing.md)
