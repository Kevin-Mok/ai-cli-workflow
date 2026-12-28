# Paste Kitty selections into tmux

- [x] Compare X11 selections with the tmux buffer. Both X selections matched, tmux differed.
- [x] Test shell middle-click with stale tmux text and preserve mouse-aware apps.
- [x] Verify native Kitty drag to both selections and paste into fish. Apply only reviewed settings.

Keep bracketed paste and avoid sending clipboard data as shell code. Automatic
copy can replace clipboard contents. Restore prior bindings and Kitty setting to undo.

## Verification and review

Run python3 tests/test_tmux_scrolling.py and python3 tests/test_kitty_tmux_copy.py.
All 32 checks passed. The isolated two-window test in the incident verified
soft wraps and fish input. Follow docs/smoke-tests.md for the physical check.
Only native selections auto-copy. Keep unrelated staged changes and prior
ledger edits outside this commit. No Bite daemon changes required.
