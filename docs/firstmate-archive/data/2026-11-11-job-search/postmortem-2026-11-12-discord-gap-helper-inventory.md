# Discord gap inventory helper filename correction

A read-only inventory command guessed tests/helpers/review-action-process.ts instead of reading the helper path already named in the test. The cat diagnostic reported no such file; the grouped command continued. No product or runtime failure occurred and no source/index/proof was changed.

- Symptom/evidence: absent guessed helper filename during inbox007 read-only check. Actual reference is tests/discord-review-actions.test.ts:168 -> tests/helpers/discord-review-process.ts.
- Cause: avoidable filename inference. Resolution: read the exact existing test reference and actual helper; no retry of the guessed path, code change or external action.
- Verification: actual helper read successfully; frozen index remains028e0fac50e7da2263af6188d4df0d9bedfb1baa, no unstaged tracked edits.
- Lookup: canonical postmortem-memory search query "wrong helper filename read-only inventory" returned lexical but unrelated backup/browser/benchmark findings. No applicable remedy; existing tasks/lessons.md already says inspect paths before reading. No new engineering learning proposed.
- Scope: latest inbox007 freezes the repository/index/proofs, so the incident is private task material instead of a tracked docs/postmortem change. Global ledger registration at /home/kevin/linux-config/dot_agents/skills/postmortem-memory remains owner-only; no outside write or installed-copy edit is authorized. This is bookkeeping, not a product blocker.
