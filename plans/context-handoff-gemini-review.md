# context-handoff: cherry-pick the Gemini review

Scope: skill, handoff format, contract test, catalog and admission records.
Assumption: apply only findings that keep existing contract strings.
Risk: live agents read the changed trigger; rollback is reverting the commit.

- [x] Contract assertions RED, then GREEN (4 passed).
- [x] trigger-eval holds at 54/61.
- [x] Paste-back doc: `prompts/gemini-context-handoff-review-feedback.md`.

Review notes: `test_skill_admissions` (6 failures) and `sync-vetted-skills
--check` (16 entries) failed the same way before this change.

Milestone `fix(context-handoff)`: edits done; next is commit and push; no blockers.
