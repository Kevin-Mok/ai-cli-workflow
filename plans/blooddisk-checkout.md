# Restore default BloodDisk launches

- [x] Reproduce exit 2 with a spaced folder. The launcher assumes the former layout.
- [x] Test both layouts in tests/test_blooddisk.py and adjust dot_local/bin/executable_blooddisk.
- [x] Run the launcher suite and refresh the installed script. Verify the folder remains one argument.

Keep the original checkout when present and honor explicit overrides. Use the relocated upstream
checkout when the original is absent. Never select a fork implicitly. Leave app code, release
installer and unrelated dirty files untouched. Isolate the ledger entry. Roll back by restoring
the launcher and refreshing it. An explicit --dir remains available for alternate trees.

## Verification and review

The new test failed with exit 2 before the fix. Afterward,
`python3 -m unittest discover -s tests -p 'test_blooddisk*.py'` passed 30 tests.
After scoped refresh, the live file matched the source. Running blooddisk from
the mounted folder opened an X11 window. The JSON dry run preserved spaces.
The fix changes checkout selection only. No scan results were evaluated.
