# Check Quixel before modeling

Extend the existing open asset rule across projects. This policy change covers research. The playable Brightwick prototype belongs in its separate branch.

- [x] Confirm the seller URL was missing from AGENTS.md with grep -F (exit 1).
- [x] Compare five [Quixel listings](https://www.fab.com/sellers/Quixel%20Megascans) against current props. Firewood fits the trail log stack. Old Stone Well could supply masonry beneath the existing roof. Both need conversion or adaptation to the game’s mesh format. No purchase or license assumed.
- [x] Record the admission, update the exact rule test and verify the live copy.

## Verification and review

- `python3 -m unittest discover -s tests -p test_skill_admissions.py` passed all seven tests after correcting the [index and rule cost](../docs/postmortem/2026-12-30-quixel-lookup.md).
- `scripts/trigger-eval --check` passed at 79/87, unchanged. `scripts/trim-benchmark --check` returned 1 before and after for both instruction files and total loaded bytes. The rule grew by 110 bytes.
- Scoped `refresh-config` succeeded. Checked the live Codex symlink for the seller URL and compared the installed vetted skills and incident ledger against source. The targeted incident check returned zero errors.

Keep open-source checks distinct from Fab licensing. Stage only the new incident in the shared ledger. Revert this policy commit and refresh to roll back.
