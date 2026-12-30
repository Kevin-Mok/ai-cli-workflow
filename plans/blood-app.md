# Blood App migration

Replace the Blood rewrite skill in place. Keep the port workflow, project layout and gates usable for new apps too.

## Scope and progress

- [x] Freeze the port case and measure the current gates. The installed source matches all five files byte for byte. Claude uses a managed directory link.
- [x] Require an explicit project pin in the bootstrap and cover dry run, generation and overwrite refusal.
- [x] Admit the renamed skill, update the expected route, installation allowlist, catalog and standing feedback.
- [x] Apply only the managed files, compare the installed bytes, archive the former installation and check both harnesses.

Keep the unrelated Blood upgrade addition to sync-paths unstaged alongside the existing Jarvis, OpenCode, postmortem, upgrade and handoff work. No compiler default changes. The existing bootstrap is a Bash resource called through bash.

## Verification and review

Before edits, seven admission tests passed and scripts/trigger-eval --check scored 76/84 (exit 0). scripts/trim-benchmark --check already failed both AGENTS size limits and loaded bytes. scripts/sync-vetted-skills --check reported 27 issues including two missing entries for the outgoing name (both scripts exited 1). Compare the individual failures after installation. Keep the frozen case ID and prompt unchanged.

Rollback by reverting the migration commit, applying the restored allowlist and restoring the old archive if needed. Verify the restored bytes before archiving the replacement. Never overwrite a changed live directory.

## Delivery evidence

The old bootstrap preview accepted a missing pin. The new tests initially failed with two failures and one error at the missing path. After migration, both `python3 -m unittest discover -s tests -p test_blood_app.py` (3) and `python3 -m unittest discover -s tests -p test_skill_admissions.py` (7) exited 0. The admission scored 3.60 against the prior port workflow, plan, reusable-script and gh-prior-repos. The first routing run caught the changed label hash. Only the two fingerprints and the expected skill changed. All per-case outcomes matched. The final routing score stayed 76/84 (exit 0). Trim still exits 1 for the identical five reasons. Inventory still exits 1 with 25 unrelated issues, down from 27.

Scoped fish refresh-config installed all six files. Directory comparisons against both harness paths exited 0. The installed generator produced a temporary Blood 0.0.25 project with `PASS core/model.blood 1 tests`. skill-audit archived the byte-checked former directory and refresh removed its managed link. No lingering old link. A new session can use the new name. See the [incident](../docs/postmortem/2026-12-30-blood-app-rename.md).

Milestone `feat(skills): rename Blood rewrite to Blood App` completes this migration. Keep the unrelated baseline failures separate.
