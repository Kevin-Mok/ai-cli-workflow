# Publish Blood apps under Bloodstack

Use the verified GitHub owner `blood-stack` when publishing a Blood app. The user corrected a personal-account lookup for a checkout without a remote. The organization hosts both public and private repositories. Ownership alone grants no permission to create or transfer a repository.

- [x] Check the owner with `gh api orgs/blood-stack` and confirm its display name. The original skill contained no `blood-stack/` target.
- [x] Compare installed and tracked skills. Both copies match. Keep unrelated configuration, incident records and in-progress work out of the commit.
- [x] Record the admission, update the skill, inventory and append-only feedback, keeping its description and routing fixtures intact.
- [x] Compare the four skill checks with baseline, apply only the updated configuration and verify the installed instructions.

Before changes, seven admission tests passed and routing scored 76/84. Trim had five budget failures and inventory had 25 existing issues. Roll back the skill and recorded measurements together if the owner changes. Preserve the feedback history.

## Verification

The owner API returned login `blood-stack` and name `bloodstack`. After explicit public approval, GitHub confirmed `blood-stack/bspotify` and both origin URLs. No existing remote was replaced.

- `python3 -m unittest discover -s tests -p test_skill_admissions.py` passed all seven tests, exit 0, after correcting the [measurement record](../docs/postmortem/2026-12-30-gh-publish-blood.md).
- `scripts/trigger-eval --check` exited 0. All 84 results matched the baseline. `scripts/trim-benchmark --check` and `scripts/sync-vetted-skills --check` each exited 1 with unchanged failures. Only the skill body grew, by 217 bytes.
- The targeted incident check and scoped refresh exited 0. Byte comparison verified the skill, inventory and incident ledger under both installed skill roots. The feedback log remains source-only.

## Delivery review

Commit f9d7a6cc published the nine intended paths plus two unrelated microphone files staged during the hook. The [incident](../docs/postmortem/2026-12-30-gh-publish-blood.md) records the separate inspection, matching reviewed changes and later documentation commit. Use an isolated index and compare the exact tree before any follow-up push. Do not rewrite history.
