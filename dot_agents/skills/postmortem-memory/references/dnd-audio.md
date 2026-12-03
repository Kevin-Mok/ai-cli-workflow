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
