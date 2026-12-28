# Keep every version in the changelog

For every project version bump, preserve prior entries and record the new version in the same commit. Use the existing changelog where available. This rule does not require a release.

- [x] Check the audit baseline and protect existing dirty config and ledger edits.
- [x] Record admission, check the canonical rule and refresh the live instructions.
- [x] Compare admission, routing, trim and inventory checks to baseline.

Review the live symlink and the exact staged diff. Revert the rule, audit record and check together if needed. The existing trim overruns and 27 inventory gaps are outside this change.

The missing-rule assertion failed before editing. All seven admission tests pass after recording the rule in the active ledger. Trigger evaluation passed. Trim still exceeds the existing instruction and total byte budgets, with 197 bytes added to the canonical file. Inventory still reports 27 gaps. Scoped refresh passed and the live Codex symlink contains the patch rule.
