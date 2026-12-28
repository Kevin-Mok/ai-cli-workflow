# Copy tmux drags on release

- [x] Trace the running ws2 path. Both tmux tables freeze without exporting.
- [x] Test release in an isolated tmux server with stale X selections.
- [x] Publish to PRIMARY and Bite without clearing history or changing global copy policy.
- [x] Apply only the release bindings and verify both tables and repeat copy.

## Review notes

Drag replaces clipboard contents, including sensitive text. Preserve existing
middle-click, edge parking and Ctrl+Shift+C. Restore the two old mappings to undo.

## Verification and delivery

The focused release test failed with old PRIMARY (exit 1). With copy=false,
both X selections matched the selected buffer in both tables. Running
python3 tests/test_tmux_scrolling.py and python3 tests/test_kitty_tmux_copy.py
passed 26 and 8 checks (exit 0). The apply script exited 0. Both live
bindings contain copy-pipe-no-clear and both clients stayed attached.
The physical ws2 gesture remains untested. Deliver as one dotfiles fix.
