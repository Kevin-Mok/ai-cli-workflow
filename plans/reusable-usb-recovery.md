# Reusable 8 TB USB recovery

Make the screenshot drive recovery available from the checkout. Diagnose the live mount without sudo, then optionally replace a stale mount with a read-only ext4 mount selected by filesystem UUID.

The existing automount helper owns persistent setup. The recovery script targets the existing `/mnt/usb-8tb` fstab entry and supports new kernel device names on subsequent disconnects. Apply requires interactive sudo and temporarily pauses the automount. Active devices and unexpected mounts must be preserved. A normal subsequent boot resumes configured automount behavior.

- [x] Capture dirty state and preserve unrelated README, smoke-test, feedback, and memory ledger edits.
- [x] Observe a failing command-level fixture for a surviving stale mount and a re-enumerated partition.
- [x] Add the recovery helper, update canonical one-time-fix guidance and document verification.
- [x] Verify mocked cases, host diagnostic mode, policy and incident evidence.

Automated verification uses `python3 -m unittest discover -s tests -p test_usb_8tb_recovery.py`. It exercises diagnosis, safe refusal, busy mounts, and the expected privileged commands without running them. On the host, run `--check` first and run `--apply` only during an actual incident after closing users of the disk. Confirm `ro,noload` with `findmnt` and list the screenshot directory. An active automount may take over after a reboot. To roll back the repo change, remove only this task's script, tests, and documentation changes.

The fixture initially failed because the command did not exist. All five tests passed after implementation, and `bash -n scripts/executable_recover-usb-8tb` passed. Native `--check --plain` reported stale `/dev/sdd1` and reattached `/dev/sde1`. Interactive sudo recovery remains pending. The targeted postmortem memory check passed, and the trim benchmark measured an eight-byte decrease in the canonical instruction file. The live `~/.codex/AGENTS.md` is outside this host's chezmoi management, so its existing manual-command rule was updated directly and checked alongside the tracked rule. No full configuration refresh or commit was performed.

Follow-up completed the chezmoi source rename, updated the canonical and live naming and refresh rules, and reran all five tests against the renamed source. The mounted-device diagnosis also passed from the installed `~/scripts/recover-usb-8tb`, whose bytes match the repo source. `refresh-config` exited 0 and printed `REFRESH COMPLETE`. A mode-only MIME import in the first run was corrected before the second successful refresh. No live USB recovery or commit was performed.
