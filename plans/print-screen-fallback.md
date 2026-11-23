# Keep Print Screen working when the USB drive is read-only

Print Screen and Ctrl+Print Screen should save and copy screenshots through
the existing i3 helper even when the usual USB-backed folder is unavailable.
The helper will prefer the usual folder and use `~/Screenshots` as its local
fallback. An explicit directory remains authoritative.

## Context and scope

i3 already launches the helper on the correct X display. The user verified
region capture with an explicit local destination. The normal folder resolves
to `/mnt/usb-8tb`, which the live host reports as mounted read-only. The
postmortem lookup for “screenshot read-only USB i3 save before clipboard”
found the earlier i3 helper incident. That incident supports testing the same
save-and-copy path, while the current evidence points at the destination.
Preserve the dirty worktree and leave the USB mount and i3 bindings alone.

## Implementation and verification

- [x] Capture initial Git status and confirm the live shortcut and mount.
- [x] Observe the existing helper fail a fallback regression.
- [x] Route default captures to a local directory when the USB folder is unwritable.
- [x] Verify the default, fallback, explicit-directory and cancellation cases.
- [x] Deploy the helper and verify its installed path and the running bindings.

Run `python3 tests/test_i3_screenshots.py` and
`bash -n scripts/executable_i3-screenshot`. On the desktop, press Print
Screen, drag a region and confirm the new PNG appears in `~/Screenshots`
and pastes into an image-capable app. Check Ctrl+Print Screen and Escape.

## Evidence and review

- The original helper exited 1 on the unavailable primary directory
  fixture. After the change, the same test passed, along with Bash syntax,
  ShellCheck and the scoped whitespace check.
- `chezmoi apply --no-tty -- "$HOME/scripts/i3-screenshot"` exited 0 and
  `cmp` confirmed the installed helper matches the source. Live i3 reports
  both bindings calling that helper. The full refresh would apply unrelated
  pending dotfiles, so deployment targeted only the changed executable.
- An isolated i3/Xvfb Print event saved a 131 × 131 PNG in the fallback and
  the clipboard bytes matched the PNG. The isolated home used the actual
  read-only USB directory through its `Pictures` link. The physical key
  and paste into a live app remain manual checks.

## Delivery milestone

The `fix(i3): fall back to local screenshot storage` commit groups the
helper, regression coverage, screenshot-specific documentation, and the
isolated verification incident. Existing edits in shared docs and the
incident ledger are outside its scope. GitHub `main` was confirmed to
precede the unrelated local sprite-shortcut commit, so a direct push from
this branch would publish that commit too.

## Risks and rollback

The local destination depends on a writable home filesystem. If the primary
folder becomes unwritable after the check, that capture can still fail.
Rollback consists of restoring and reapplying the previous helper. Existing
screenshots in either directory are unaffected.
