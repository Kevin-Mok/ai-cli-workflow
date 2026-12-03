# Discord chime bypasses the notification mute

The left i3 bar can show Silent while Discord still plays a notification sound.
Trace the desktop notification and native playback paths, then verify the mode
with a fresh Discord notification.

The block writes `codex-notification-sound/audio-muted`, which the shared audio
helper reads. The block does not currently signal Discord or Vesktop. The
postmortem lookup `i3blocks no volume Discord notification audio Vesktop`
returned earlier Dunst speech and classification fixes. Those apply to desktop
callbacks and do not establish how the app's own chime is generated.

The first read-only live probe hit `Operation not permitted` on the i3 socket
and failed to connect to PipeWire from the sandbox. The lookup `pactl PipeWire
desktop socket Operation not permitted i3 ipc` found the existing sandbox
workaround. The scoped retry will use desktop IPC without changing the mixer
or restarting a service. The probe failure does not establish an audio outage.

The scoped probe reached both sockets. i3 mapped the left `DVI-D-0` bar to the
secondary status configuration, the installed notification block showed
`🔇Silent`, and Dunst was unpaused. Both desktop clients were open. Dunst history
contained 16 notifications attributed to Vesktop and none labeled Discord. One
Vesktop Pulse sink input appeared as `Playback` with no media role. This is
insufficient to select only the message chime at the mixer.

The installed player reported Discord speech enabled and Ryan ready. A local
`smoke discord-dm --plain` notification reached Dunst history while Silent was
active and no mpv stream appeared during six seconds of sampling. The DND and
notification test suites also passed, 17 and 113 tests respectively. These
checks cover the shared player. Acceptance of the client chime requires a
real incoming Discord notification.

The accessibility bus listed both client windows. Its tree returned an empty
child reference under the Vesktop frame, so a first tree probe could not locate
the settings control. The app continued running. UI labels can be verified in
the settings window if a client change is selected.

The user chose spoken alerts. Vesktop's settings showed separate `New Message`
and `New Message in the channel I’m currently reading` switches. The first was
on and the second was off. A guarded click attempt stopped before changing the
setting when a fresh capture failed to locate both rows at the prior offsets.
Reading the visible labels at the current scroll position identified both rows.
The Vesktop New Message switch was then turned off, and both switches were
verified off after reopening settings. The official client's settings shortcut
did not open its settings on this desktop. Opening the visible gear and choosing
Notifications showed that both message-sound switches were already off there.

This is a local client preference. Matching desktop notifications use the
existing shared speech player, so the left bar controls that sound. No app or
audio service restart was needed. A fresh real incoming message and subjective
listening were not observed. To roll back, re-enable New Message in Vesktop.
