# Discord notification sound in Silent mode

Make Discord message alerts respect the left i3 bar's notification mode while
preserving desktop popups and voice audio. Verify the bar, the local speech
player, and the source of any remaining chime.

## Scope and decisions

The left monitor is `DVI-D-0` and uses i3's secondary bar. The live block showed
`🔇Silent`, Dunst was unpaused, and local Discord speech was enabled. Dunst's
recent Discord notifications identified Vesktop. A sampled Vesktop playback
stream had the generic name `Playback` and no media role, so the mixer provides
no evidence for a chime-only mute. Both Vesktop and official Discord are open.

The shared player already honors Silent. The user chose to use the spoken
alert exclusively. Turn off each running client's built-in message sounds using
the per-sound switches, keeping desktop notifications enabled. The current
branch has pre-existing changes in the i3block,
Vesktop config, README, smoke tests, and postmortem ledger. Preserve those edits.

## Checklist

- [x] Confirm installed bar mode, Dunst pause state, and speech configuration.
- [x] Identify local app metadata and check the existing notification tests.
- [x] Establish the intended native chime behavior with the user.
- [x] Apply the message-sound preference in Vesktop and verify both clients.
- [x] Update the operating guide and smoke check for the separate chime setting.
- [x] Register and verify the incident evidence for the client setting.

## Verification and rollback

Automated baseline and regression commands are `python3 -B -m unittest discover
-s tests -p 'test_*dnd.py'` and `python3 -B -m unittest discover -s tests -p
'test_codex_notification*.py'`. In the initial run, 17 and 113 tests passed,
respectively. They cover the shared player, including Discord speech gating.
On the desktop the installed smoke command exited 0. The synthetic DM appeared
in Dunst history and no mpv stream appeared during six seconds of sampling.
Vesktop's New Message switch was on before the change. Reopening Vesktop
settings showed both message-sound switches off. The official Discord client
also showed both off and required no change. A fresh real Discord event remains
unverified.

The targeted postmortem ledger check exited 0 with no missing or changed
sources, `git diff --check` passed for the edited tracked files, and a final
desktop read showed `🔇Silent` with Discord speech enabled and Ryan ready.

Run `~/.config/i3blocks/scripts/dnd` and
`~/scripts/codex-notification-sound status --plain` to verify the installed mode
and speech setting. With Silent selected, run
`~/scripts/codex-notification-sound smoke discord-dm --plain` to verify Dunst
delivery without speech. For the built-in chime, receive a real notification
with Vesktop in the background. Restore the starting bar mode after comparison.
Re-enable `New Message` in the same app's notification settings to restore its
native chime.

The initial audio and i3 IPC probes were blocked by the sandbox. Scoped desktop
probes succeeded. [Incident evidence](../docs/postmortem/2026-12-03-discord-notification-silent-mode.md)

## Delivery milestone

`docs(notifications): document Discord silent mode` records the guide, README
row, smoke check, lesson, incident and its ledger entry. Scope uses direct
session edits because the helper could not recognize the recorded writes. The
existing workspace changes and the local Discord client preference are outside
the commit. The configured upstream is `origin/main`. At initial inspection
the local and upstream branches had diverged, so delivery must preserve both
histories and keep unrelated local commits outside the push.
