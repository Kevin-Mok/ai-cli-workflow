# Clear notifications with Super+Backspace

Dismiss displayed and queued Dunst notifications in i3. Preserve history and Ctrl+Backspace.

- [x] Confirm Q11 position 2 reports Windows on both layers with `~/scripts/q11-pin-modifiers status`. X11 maps Super to Mod4. The exact binding was absent before editing.
- [x] Add one global binding in `dot_config/i3/config.tmpl` and document the physical check.
- [x] Validate with `i3 -C -c ~/.config/i3/config`, reload and check the active config. Follow the Q11 check in docs/smoke-tests.md.

## Review

Test dismissal away from live alerts. Leave unrelated dirty files untouched. To roll back, remove the binding, refresh the i3 config and reload i3.

Verified i3 syntax, successful reload and one active binding via raw IPC. Isolated Dunst displayed two alerts and closed both. Physical keypress untested.
