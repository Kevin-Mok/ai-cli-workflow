# Ubuntu upgrade worker prompt

Spec: `plans/ubuntu-upgrade.md` (tracked after `docs(plan): add ubuntu-upgrade`).
Check files: `tests/test_backup_pc.py`, `tests/test_ubuntu_upgrade.py` (created by
card `ubuntu-upgrade-check`), `scripts/executable_ubuntu-upgrade`.
Launch tool: `handoff-sa`, model `opendesign/deepseek-v4.1-flash-eco` (1214 eco,
one fresh `opencode run` process per card, main checkout, no worktree).

## Shared template

```text
Read plans/ubuntu-upgrade.md. Do card {{card}} only. Report status, files, commands with exit codes, risks.
```

Retry adds the same suffix as `handoff-sa --retry-note`:
` Previous attempt failed: {{failure_note}}`

Every card's card section in the plan names its owned files, forbidden files,
contract, RED/GREEN tests, done-check and commit subject. The worker stages and
commits only the card's owned files with `git add {{owned_files}}` then
`git commit -m "{{commit_subject}}" -- {{owned_files}}`; it does not push and
never stages the protected dirty files listed in the plan. `run-upgrade` is an
operator card: Kevin runs every sudo command; no worker runs it.

## Card values and launch commands

Run from `/home/kevin/linux-config`, one card at a time in this order.

| `{{card}}` | `{{owned_files}}` | Done-check | `{{commit_subject}}` |
| --- | --- | --- | --- |
| `restore-tty` | `scripts/executable_backup-pc tests/test_backup_pc.py docs/backup-pc-quickstart.md docs/backup-pc-recovery.md README.md docs/postmortem/2026-11-02-restore-confirmation-stdin.md dot_agents/skills/postmortem-memory-fix/references/backup-restore-confirmation.md` | `python3 -B -m unittest tests/test_backup_pc.py` | `fix(backup-pc): read restore confirmation from the controlling terminal` |
| `ubuntu-upgrade-check` | `scripts/executable_ubuntu-upgrade tests/test_ubuntu_upgrade.py` | `python3 -B -m unittest tests/test_ubuntu_upgrade.py` | `feat(scripts): add ubuntu-upgrade preflight and postflight` |
| `ubuntu-upgrade-backup` | `scripts/executable_ubuntu-upgrade tests/test_ubuntu_upgrade.py` | `python3 -B -m unittest tests/test_ubuntu_upgrade.py` | `feat(scripts): add ubuntu-upgrade backup, inventory and sources` |
| `ubuntu-upgrade-docs` | `docs/ubuntu-upgrade.md docs/smoke-tests.md README.md` | `grep -c ubuntu-upgrade docs/ubuntu-upgrade.md docs/smoke-tests.md README.md` | `docs: add ubuntu-upgrade runbook and smoke checks` |
| `backup-pc-26` | `scripts/executable_backup-pc tests/test_backup_pc.py docs/backup-pc-quickstart.md docs/backup-pc-recovery.md README.md` | `python3 -B -m unittest discover -s tests -p 'test_backup_pc*.py'` | `feat(backup-pc): accept Ubuntu 26.04 sources` |

Exact launch commands (run one, wait for exit, verify, tick the plan, commit the
plan, fetch-rebase-push, then start the next):

```fish
handoff-sa plans/ubuntu-upgrade.md restore-tty
```

```fish
handoff-sa plans/ubuntu-upgrade.md ubuntu-upgrade-check
```

```fish
handoff-sa plans/ubuntu-upgrade.md ubuntu-upgrade-backup
```

```fish
handoff-sa plans/ubuntu-upgrade.md ubuntu-upgrade-docs
```

```fish
handoff-sa plans/ubuntu-upgrade.md backup-pc-26
```

Retry once on failure with the worker's failure output:

```fish
handoff-sa plans/ubuntu-upgrade.md <card> --retry-note "<failure output>"
```

Operator card between `ubuntu-upgrade-docs` and `backup-pc-26`: Kevin follows
`## Card run-upgrade` in `plans/ubuntu-upgrade.md`; the orchestrator records
evidence, commits `docs(plan): record ubuntu 26.04 upgrade evidence`, and
pushes.
