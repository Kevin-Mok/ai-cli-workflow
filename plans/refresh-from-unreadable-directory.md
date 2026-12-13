# Refresh from an unreadable directory

Restore `refresh-config` from a terminal on a stale filesystem and check the separate ranger startup diagnostics. Preserve the real backup containment guard and the read-only USB recovery procedure.

- [x] Capture dirty state and reproduce the interpreter error from the screenshot directory.
- [x] Add failing fixtures and isolate Python in refresh and shortcut regeneration.
- [x] Verify the fix in fixtures and run refresh from the affected directory.
- [x] Address reproducible ranger configuration warnings within their owning files and verify startup.

Keep the live mount and user processes intact during verification. Existing work in README, smoke tests, postmortem memory and plans is protected. Roll back only the new refresh/ranger changes if the isolated checks regress.

Automated evidence includes `bash tests/test_refresh_config_function.sh`, `python3 -B -m unittest discover -s tests -p test_reserved_fish_shortcut.py`, `fish -n dot_config/fish/functions/refresh-config.fish` and `bash -n scripts/executable_sync-shortcuts`. Both command-level fixtures failed before the isolation changes and passed afterward. A full refresh from the stale screenshot directory exited 0. Ranger compiled with Python escape warnings treated as errors and exited 0 in a pseudoterminal using a copy of the applied configuration. The separate storage recovery path still needs the user's interactive sudo. No commit was made.
