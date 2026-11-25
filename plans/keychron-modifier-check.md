# Keychron Q11 modifier check

Keep the Q11’s physical switch in Win mode for the expected modifier positions. Add a reusable X11 check that reads the actual keys and explains how to recover when their positions are reversed.

## Scope and decisions

The live X11 map assigns Alt to Mod1 and Super to Mod4. Live i3 uses Mod1+2 for workspace 2 and Mod4+2 for Redshift. The reported positions match the Q11’s documented Mac layer, pending a physical check. Keep the repair at the keyboard’s persistent hardware switch. The diagnostic will open a focused Python/Tk window, sample the two keys by position, and print the outcome. It will use the desktop’s existing Python 3 and Tk installation. It will time out or cancel without setting a keymap.

Track the check in `scripts/`, write the defining X11 integration test in `tests/`, and document usage in `README.md` and `docs/smoke-tests.md`. The initial Git status contained existing changes, including in those two documentation files. Preserve them and apply only the new hunks. Rollback is removal of the new helper and its documentation. A test under Xvfb can verify the helper and its interaction via synthesized X11 key events. Only a person at the Q11 can prove the switch position and real key behavior.

## Checklist

- [x] Capture worktree status, check prior incidents, confirm live i3 and X11 bindings, and check the Q11 manual.
- [x] Run the focused CLI integration tests before implementing the helper and observe RED.
- [x] Implement the read-only check and verify expected, reversed, unexpected and cancelled input under Xvfb.
- [x] Document how to run it from the repo and when to move the Q11 switch to Win. Review the diff and install through a one-target chezmoi apply.
- [x] Record verification and remaining physical checks.

## Verification

Run `python3 -B tests/test_q11_modifiers.py`. From the X11 session, run `./scripts/executable_check-q11-modifiers`, then tap the two keys by position. With the switch in Win, the helper should report Windows then Alt. With it in Mac, it should identify the reversed order and show how to restore Win mode. With the switch back in Win, Alt+2 should select workspace 2 and Windows+2 should select 2300 K. Restore the previous workspace and Redshift preset after checking.

See [incident notes](../docs/postmortem/2026-11-25-keychron-alt-super.md) for the observed symptoms and scoped IPC probe.

## Results and review

- RED before implementation was four failures for the missing executable. GREEN was four passing tests in a disposable Xvfb session with scoped socket access. The installed helper was executable and byte-identical to its source. With `DISPLAY` unset, it showed the X11 guidance and exited 2.
- Raw i3 IPC confirmed Mod1+2 selects workspace 2 and Mod4+2 selects 2300 K. The broader Redshift smoke checker failed on its Up-adjustment assertion. No binding changes were made.
- `refresh-config` has no target scope and would apply unrelated local changes. Chezmoi applied only `~/scripts/check-q11-modifiers`.
- The user ran the installed checker on the physical keyboard and observed Alt then Windows. The switch position and the result after selecting Win still need confirmation.

## Revised physical positions

The user reports the same behavior and wants positions 2 and 4 of the left bottom row to be Windows and Alt, counting Ctrl as position 1. Leave position 3 as assigned by the user. The Q11 ANSI VIA descriptor maps these positions to matrix row 5, columns 2 and 4. A read-only VIA query observed `7f02 7f04` on layer 0 and `00e3 00e2` on layer 2. Layer 2 already matches the requested positions. Pin the same standard Windows and Alt keycodes on layer 0, using a guarded VIA write to two known cells and preserving the original keycodes for rollback. Leave Ctrl, position 3, and all other layers alone.

- [x] Observe the incorrect stored mapping and confirm supported VIA GET/SET protocol and the exact ANSI coordinates.
- [x] Save the original layer 0 values locally, apply the two-cell change, and read back both layers. The helper aborts on a mismatched precondition.
- [x] Default the installed X11 checker to the fourth position and retain the third as an option. Five integration cases passed in Xvfb. The installed helper matched its source and reported position 4 as the default.
- [x] Record the user's confirmation that the issue is fixed. A cold reconnect and checks in both physical switch positions remain unobserved.

The guarded firmware helper is `scripts/executable_q11-pin-modifiers`. `status` reads both base layers, `apply` backs up the original cells before writing, and `restore` requires the matching backup. The hardware readback after apply showed `00e3 00e2` on both layers. The local backup contained `7f02 7f04`.

## Commit milestone

`fix(keyboard): pin Q11 Alt and Super positions` includes the two helpers, focused tests, usage and smoke-test documentation, and the incident and learning record. The scope helper could not see the session writes. Direct edits and the pre-write Git status identify the eligible files and hunks. The current branch already contains two unrelated unpublished commits, so pushing the Q11 change to its configured upstream would also publish those commits.
