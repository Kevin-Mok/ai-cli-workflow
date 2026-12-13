# i3 login workspace routing

Keep the login bar free of malformed workspaces. Restore browsers to 3, Discord to 6, and use 1 as the default for unassigned windows.

## Scope and decisions

The active and tracked i3 configs both embed a Pango label inside a single-quoted startup shell command. The shell strips the markup's attribute quotes. Keep the existing workspace labels, monitor rules, application-specific assignments, manual shortcuts, and Speechnotes scratchpad. Apply the matching patch to the installed config when it is excluded from chezmoi. The i3 template, README, smoke tests and lesson log already have unrelated edits to preserve.

## Checklist

- [x] Inspect installed startup commands and live workspace state. Chrome and Vesktop had already been moved to canonical workspaces; POSIX shell expansion demonstrated quote loss.
- [x] Demonstrate malformed names in a fresh isolated i3 session with fixture windows.
- [x] Replace shell-embedded launch destinations with native i3 assignments and set the login default.
- [x] Verify isolated startup, markup, and existing bindings. Apply the scoped installed patch, validate it, and reload i3 once.
- [x] Record verification and the manual login check.

## Verification and rollback

Run `python3 -m unittest discover -s tests -p test_i3_login_workspaces.py` and `python3 scripts/smoke_workspace_icons.py`. After deployment validate with `i3 -C -c ~/.config/i3/config`, reload once, and inspect workspace names and window classes over IPC. At a later fresh login, check Chrome on 3, Vesktop on 6, and an unassigned window on 1. Roll back the startup and assignment hunks in the tracked and installed configs and reload once.

Postmortem-memory lookup `i3 reboot blank workspace window routing` returned workspace label activation as the closest match. Its exact-name inspection applies. The earlier rename workaround did not address startup shell quote loss.

## Evidence and review

- RED exited 1 on a malformed workspace 6 holding Chrome. GREEN passed with Chrome, Firefox, Brave, Discord, Vesktop, a generic startup window, a generic window after manually selecting 2, and the Speechnotes instance exclusion.
- The workspace icon checker passed offline and over live IPC. The i3blocks 4K suite passed 23 tests. The full rendered template passed `i3 -C` with a writable temporary runtime directory. Existing wheel-binding deprecations remain.
- The installed i3 config passed validation and reloaded once. Raw IPC config matched disk byte for byte, all current workspace names were canonical, Chrome was on 3 and Vesktop was on 6. The direct before/after window and focus check was interrupted by JSON parsing in the activation helper; a second reload was unnecessary.
- Full refresh was skipped because i3 is ignored by chezmoi on this host and the unrelated MIME file would be re-imported. The live backup is `/tmp/i3-login-activation.rnN7G84y/config.before`. A physical reboot was deferred to the next normal login.
