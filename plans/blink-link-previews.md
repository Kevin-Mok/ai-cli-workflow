# Check shared links with Blink

Use Blink to inspect public cards before and after a revision. Keep browser previews in Chrome.

- [x] Check CLI and baseline. The local build works without PATH installation. Public GitHub returned five platform estimates. A 404 supplies no card evidence.
- [x] Update AGENTS, gh-publish, admission records and usage checks. Preserve feedback-only and image-only scope. No live GitHub edits.
- [x] Apply the skill with scoped refresh-config, compare live files and repeat the four skill-audit checks.

Review the public repository URL with Blink and compare it with the saved HTML fixture offline. Cache results may differ. Revert only this documentation commit for rollback and refresh the skill again. Leave unrelated dirty files untouched.

## Verification and review

- Run the command in the Public link previews section of docs/smoke-tests.md. Observed five estimates and a 1200×600 served PNG. The Blink checkout's saved bloodstack.dev fixture also returned five estimates with `--html-file` and `--all --audit`.
- Scoped fish refresh-config succeeded. Both skills and the live Codex policy matched source with cmp.
- `python3 -m unittest discover -s tests -p test_skill_admissions.py` passed 7/7. `scripts/trigger-eval --check` passed at 75/83.
- `scripts/sync-vetted-skills --check` dropped from 28 issues to 27, clearing gh-publish. `scripts/trim-benchmark --check` still exceeded both policy budgets and total loaded bytes. Keep the existing limits.
- Milestone `docs: audit public link previews with Blink`. No upload or metadata mutation tested. Next check the served card after an authorized update.
