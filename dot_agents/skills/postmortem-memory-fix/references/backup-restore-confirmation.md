# Backup restore confirmation

Check interactive confirmation separately from archive integrity and dry-run readiness.

## local-backup-restore-stdin-confirmation — resolved

- Status: **resolved**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: ERASE prompt receives EOF and cancels before destructive operations.
- Applicability: Embedded Python supplied through a stdin heredoc, followed by input().
- Diagnostics: Inspect launcher and confirmation; use an isolated heredoc reproducer, never a real disk erase.
- Remedy: `scripts/executable_backup-pc` `confirm()` opens `TTY_PATH` (`/dev/tty`) with `os.open`/`os.write`, prompts and reads the answer from that descriptor, and `restore()` calls it instead of `input()`; raw descriptor I/O is required because a tty cannot be seeked and buffered read-write text mode rejects it. Falls back to `input(prompt)` when `/dev/tty` is unavailable, so pipes still cancel safely and explicit erase consent remains.
- Verification: `python3 -B -m unittest tests/test_backup_pc.py` prints `OK`; `test_confirm_reads_controlling_terminal` exercises a pty and asserts module `input` is never called, `test_confirm_falls_back_when_tty_unavailable` covers the fallback. Kept EOF/interrupt as a cancel.
- Limitations: Boot acceptance and a real replacement-disk restore remain unverified; bundles written before the fix embed the old helper.
- Source: [2026-11-02-restore-confirmation-stdin.md](/home/kevin/linux-config/docs/postmortem/2026-11-02-restore-confirmation-stdin.md) (SHA-256 `1d3dd7eb6140d1fbb8c7a583ab7a5e82aacf4fc0a98d75afc95add8fc8720e1f`).
