# Keychron Q11 Alt and Super positions

Check the keyboard’s physical Mac/Win switch when the two left modifiers trade positions and Alt-number triggers Redshift.

## Symptom and evidence

The user reported that the expected Alt key triggered Redshift and the key immediately right of left Ctrl acted as Alt. The active X11 device list included a Keychron Q11. The loaded i3 configuration binds Mod1+2 to workspace 2 and Mod4+2 to the 2300 K Redshift preset. X11 reports keycode 64 as Alt_L in Mod1 and 133 as Super_L in Mod4, with a US layout and no configured XKB swap option.

The [Keychron Q11 manual](https://www.keychron.com/pages/keychron-q11-user-manual) documents Mac mode as Ctrl, Option, Command and Win mode as Ctrl, Windows, Alt on the left half. The reported key position matches Mac mode. The switch position and physical result require confirmation at the keyboard.

## Diagnostics and recovery

Postmortem-memory searches for `Alt Super Windows keyboard modifier swapped i3 xkb Redshift workspaces` and `xmodmap unable open display X11 sandbox` returned existing i3 runtime guidance and unrelated shortcut incidents. Prior workspace and Redshift reports confirm the intended binding split. The default sandbox blocked X11 and i3 IPC. Scoped host access returned the X11 mapping. The first i3 pipeline failed to parse its input as JSON. Retrying with raw IPC output via `i3-msg -r -t get_config` returned valid JSON and confirmed the two bindings. The probes made no desktop changes.

## Status and next step

The user still observed reversed modifiers and clarified the desired physical positions. Counting left Ctrl as position 1, position 2 should be Windows and position 4 should be Alt. How the keyboard reached the reported layout is unknown.

## Reusable check diagnostics

The first Xvfb integration runs inside the workspace sandbox failed before key input, with `xdotool` unable to open the test display. Existing scoped X11 diagnostic guidance applies. A targeted ledger check also rejected the example-path alias because this invocation requires the actual local report path. Use the observed alias in the local ledger and rerun the targeted check.

The repo check passed all four integration cases with scoped access to a disposable Xvfb desktop. A scoped chezmoi apply installed only the helper. Its installed contents match the source, and it prints an actionable message and exits 2 without a display. The broader live Redshift checker exited 1 on its Up-adjustment assertion. A subsequent direct IPC check confirmed the relevant Alt+2 and Windows+2 bindings and the X11 modifier groups. The Up shortcut is outside the reported symptom.

The initial checker passed synthetic verification for both input orders. The user then ran it on the physical keyboard and reported `Alt then Windows detected`. The revised checker defaults to positions 2 and 4. Five tests passed in a disposable Xvfb session with scoped socket access, covering normal, reversed, unexpected, alternate position, and cancelled input.

## Firmware resolution

The device is Q11 ANSI VID/PID `3434:01e0`. The workspace sandbox exposes sysfs descriptors but omits the matching hidraw nodes. The search for `hidraw USB device missing sandbox Keychron VIA` returned unrelated guidance. Scoped host access found exactly one VIA raw HID interface with user access. The [VIA layout definition](https://raw.githubusercontent.com/the-via/keyboards/master/v3/keychron/q11/ansi_encoder.json) identifies row 5, columns 2 and 4 as the desired positions.

VIA GET reported layer 0 positions 2 and 4 as Option and Command and layer 2 as Windows and Alt. Saved `7f02 7f04` locally before setting Mac-layer positions 2 and 4 to `00e3 00e2`. Independent readback confirmed Windows and Alt on both base layers. Ctrl, position 3, and the other inspected layer values matched their pre-change values. The user confirmed that the issue was fixed. The persistence mechanism is the keyboard's VIA dynamic keymap. A cold reconnect and separate physical tests in each switch position were not observed.
