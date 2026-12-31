# Restore confirmation stdin is consumed by launcher

Record a restore-readiness blocker found while reviewing the dated-bundle runbook. No real restore was attempted and no disk was changed.

## Symptom, impact and evidence

scripts/executable_backup-pc executes Python using `exec python3 - "$@"` with a heredoc on stdin. restore() then calls input() for the ERASE confirmation. Python has consumed stdin as its program, so input reaches EOF and the caught EOFError cancels before destructive operations. The example bundle contains the same launcher. Restore dry-run returns before input and is unaffected. Backup does not require this input prompt.

An independent documentation reviewer reproduced the EOF using an isolated heredoc. Root verification and resolution are recorded below. Successful backup publication and archive validation do not test the real interactive launcher.

## Lookup

Postmortem-memory query `heredoc stdin EOFError` was retrieved before any remedy. Compare matching entries against this launcher; generic shell-transport guidance is not evidence of a fixed backup helper.

## Resolution

Fixed in `scripts/executable_backup-pc` (`fix(backup-pc): read restore
confirmation from the controlling terminal`). The new `confirm()` writes the
prompt to `TTY_PATH` (`/dev/tty`) through a raw `os.open`/`os.write` descriptor
and reads the answer from the same descriptor, so the heredoc launcher's
standard input is irrelevant. `restore()` calls it in place of `input()` and
still treats EOF or interrupt as a cancel. A tty cannot be seeked and buffered
read-write text mode refuses such a stream, and `open(path,'w')` would create a
regular file, so raw descriptor I/O is required. Where `/dev/tty` cannot be
opened the helper falls back to `input(prompt)`, which keeps pipe and
non-interactive runs cancelling safely.

Tests: `tests/test_backup_pc.py` `GuardTests.test_confirm_reads_controlling_terminal`
(pty master/slave: answer returned, prompt observed, module `input` never called)
and `GuardTests.test_confirm_falls_back_when_tty_unavailable`;
existing restore tests pin `TTY_PATH` to a missing path so the fallback stays
deterministic. Run `python3 -B -m unittest tests/test_backup_pc.py`; it prints
`OK`, and `bash -n scripts/executable_backup-pc` exits 0.

Bundles written before this fix still embed the old helper, so recovery uses the
fixed repo script or a new bundle. No erase or boot was performed: full restore
boot acceptance remains unverified.

## Status and next steps

Unresolved for boot acceptance only: the confirmation defect itself is fixed and tested below. Validate the full restore in a disposable VM before claiming boot recovery. Do not bypass confirmation or modify the bundled script in place, which would invalidate SHA256SUMS.

## Verification and applicability

Root independently ran an isolated Python heredoc that calls input(), catches EOFError and prints a confirmation marker: exit 0 with `confirmed: heredoc stdin is exhausted before confirmation`. This intentionally exercises the failure and is not a real restore attempt. Source inspection confirms the same pattern in both scripts/executable_backup-pc and the dated bundle helper. ext-stdin-consumed-by-child is related transport evidence but its /dev/null remedy is inappropriate for an interactive prompt and was not applied. Recovery guides now warn explicitly. No backup bytes or runtime scripts were changed.

## Learning record

local-backup-restore-stdin-confirmation is resolved for the confirmation
mechanism (confirmed, code verification scope) after the `/dev/tty` fix and pty
regression tests; full restore boot acceptance is still untested. Track this
report hash and guidance in postmortem-memory and run its targeted check. No
actual erase or boot was attempted.
