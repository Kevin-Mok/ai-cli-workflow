# bmoi migration progress

Resume from [the plan](../../plans/bmoi.md) and [preflight evidence](checks.md). The goal is bidirectional plain-file sync with live edits winning and backups retained.

## December 24, 2026

- Confirmed the two starting commits and recovered the old build script from Git history.
- Checked the active catalog against the live files. The [comparison failure](../../docs/postmortem/2026-12-24-bmoi-preflight.md) came from asking for targets excluded by the migration rules.
- Keep private differences out of Git. Leave the separate incident report, its memory records, and the OpenCode import alone.

Kevin confirmed the 417 migration exclusions. The eight managed templates are now plain files. An exact allowlist of 1,195 paths excludes the preserved targets and 29 ignored benchmark artifacts. Next, test the plain catalog in isolation. Never apply the old renderer to live files during comparison.
