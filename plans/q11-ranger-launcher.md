# Q11 Ranger launcher

Give the third key from left Ctrl on the Keychron Q11 its own Launcher modifier. Hold it with Windows and F4 to open the unsorted desktop screenshots in Ranger on i3 workspace 4. Manage the firmware mapping from the terminal.

## Scope and decisions

VIA readback on the wired Q11 ANSI showed row 5, column 3 was Command (`7f04`) on Mac and a duplicate Alt (`00e2`) on Win. Positions 2 and 4 were already Windows and Alt on both. The [VIA descriptor](https://raw.githubusercontent.com/the-via/keyboards/master/v3/keychron/q11/ansi_encoder.json) identifies the same matrix cell. Use F24 as the keyboard signal and X11 Mod3 as the modifier. Leave the existing Super+Alt+F4 Ranger chord and Redshift/Alt digit commands in place. Reserve Windows+Launcher digits for later use.

The existing guarded VIA helper covers the two base layers, with a separate rollback file for Launcher. Reflect the chosen keys and the previously pinned Mac modifiers in the tracked VIA export. The live i3 config is excluded by chezmoi on this host. Patch only the matching launch lines into the deployed file and validate before reloading. The i3 source, README and smoke checklist already have unrelated edits. Apply only the indicated hunks. Do not import unrelated live drift.

## Implementation and verification

- [x] Capture the initial Git status and confirm the Q11 cells, X11 modifiers, i3 binding and screenshot directory.
- [x] Consult postmortem memory for Q11 VIA positional modifiers and X11 sandbox access. The existing incident confirms the device, protocol and neighboring cells. Scoped host access is needed for live VIA and X11.
- [x] Observe a failing firmware-profile test and isolated i3 shortcut check.
- [x] Add the terminal mapping, update the tracked export, add the X11 and i3 entries, and document the check.
- [x] Verify CLI apply/restore with fixture data and the shortcut in Xvfb. Check actual keyboard readback and deployed i3 in the current desktop session.

Run `python3 -B tests/test_q11_launcher.py`. The isolated desktop test should launch Ranger with the intended directory from Windows+Launcher+F4 and Windows+Alt+F4. Windows+Launcher+number-row 4 should leave Ranger closed. The firmware test should exercise the guarded write, backup and restore. Run the helper with `--launcher status --details` after applying, and verify Mod3 with `xmodmap -pm`. Physically press Windows+Launcher+F4 and confirm Ranger opens the screenshot directory on workspace 4.

## Observed results

- RED confirmed the unsupported `--launcher` argument and absent F24 modifier. GREEN passed the two Launcher tests and all five existing Q11 modifier tests in disposable X sessions.
- Scoped chezmoi apply installed `~/.Xmodmap` and `~/scripts/q11-pin-modifiers` and both matched their sources. Broad `refresh-config` would import unrelated live state. Its preview showed a bidirectionally modified MIME associations file, so deployment stayed scoped.
- Both complete i3 configs passed `i3 -C` with existing wheel-binding deprecation messages. The live backup is `/tmp/q11-i3-backup-zy7mf610/config.before`. Reload and running-config readback passed. The Redshift smoke command failed on the Up adjustment on both HEAD and the current source.
- The firmware helper wrote and read back F24 on both base layers. An independent status call confirmed those values, and the original modifier status still reports Windows then Alt. The tracked VIA export matches all three cells on both base layers.
- Live X11 lists F24 as Mod3. Injecting Windows+Launcher+4 started a new Ranger process with the exact screenshots directory argument and focused workspace 4. Focus returned to the original workspace. Physical keypress and cold reconnect were deferred.
- The user reported that the physical chord did nothing after `rf` and an i3 refresh. The live config, firmware and both Q11 XInput device maps retained the mapping. Raw keycodes 133, 202 and 13 again launched Ranger in live i3. A later physical trace captured the same three keycodes from the Q11 and the user confirmed Ranger opened. Both Launcher tests and all five existing Q11 tests passed again. The earlier miss remains unexplained. See the [incident](../docs/postmortem/2026-11-25-q11-ranger-physical-chord.md).

For a follow-up in Cursor, use this prompt. “Read `plans/q11-ranger-launcher.md`. Add only the requested Windows+Launcher shortcut beside Ranger in the tracked i3 template. Keep existing chords working, add the new chord to the isolated i3 check, and update the desktop smoke checklist.”

## Commit milestone

`feat(keyboard): add Q11 Ranger launcher` contains the firmware helper, X11 and i3 mapping, tests, documentation and physical verification. Use the initial status and directly observed edits to stage only these changes. The upstream is `origin/main`, which already diverged from local `main` before this milestone. Record the actual push result in the handoff.

## F4 correction

The user clarified that the intended chord uses F4. The revised test first failed because the number-row chord still launched Ranger. After switching the tracked i3 binding to F4, both Launcher tests and all five modifier tests passed. The isolated test verified both F4 chords and checked that the Launcher digit chord did not launch Ranger.

The tracked and live i3 configs passed validation with the existing wheel-binding deprecation messages. Chezmoi excludes the live i3 file on this host and broad refresh would import other local work. Only the Launcher line was changed in the live config, with a backup at `/tmp/q11-f4-backup-h0rclkt4/config.before`. Reload readback matched the installed config. A simulated F4 chord launched Ranger in the exact directory on workspace 4. The physical F4 press remains to be checked.

## Rollback and risks

Use `~/scripts/q11-pin-modifiers --launcher restore` to restore only the backed-up third-key values. Restore the backed-up live i3 file or remove the two Launcher lines, remove the Xmodmap addition, and reload the desktop keymap and i3. The X11 mapping applies to F24 from any input device on this session. A synthetic press verifies X11/i3 routing and a hardware readback verifies storage. A physical press remains the end-to-end hardware check.
