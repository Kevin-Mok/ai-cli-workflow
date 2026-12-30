# Create the gauntlet loop skill

Generalize the multi-case experiment in [the résumé plan](resume-gauntlet-loop.md) into one discoverable skill. Keep the runner and its publishing settings unchanged.

- [x] Protect the nine unrelated paths present at start. Baseline routing passed 76/84. Trim and inventory already report budget and catalog drift.
- [x] Freeze the routing case, verify the missing skill, then record admission and add the skill and catalog entry.
- [x] Compare routing per case, validate the skill, exercise rejection and holdout decisions, and apply only the managed files.

## Review and rollback

Keep the evaluator fixed to prevent score inflation. Keep holdout results out of tuning. To roll back, revert the scoped commit and remove only the matching new installed skill after checking for local edits.

## Evidence

- The new case first failed with “expected skill absent from catalog”. Admission passed at 11.59. The continuation ledger holds the measured entry.
- `scripts/trigger-eval --check` scored 77/85 with all previous outcomes unchanged. Updated both frozen counts, including an older test still pinned to 80 cases.
- Skill Creator validation passed. An independent run of the [smoke case](../docs/smoke-tests.md#gauntlet-loop) rejected invalid A and tied C, then kept the original after B lost seven holdout points.
- Added the skill to sync-paths. Scoped fish refresh succeeded and the live skill and vetted inventory match their sources. The catalog README is outside the sync list.
- Existing trim limits remain exceeded (+106 description bytes). Inventory drift remains at 25 entries. No live paid experiments or publishing through the résumé runner.

## Unified invocation

Ship one `$gauntlet` entry point. Default to evaluation followed by bounded hill climbing. Honor evaluation-only requests without editing the target, running trials or revealing the holdout.

- [x] Confirm both newer installed files match source and protect the nine unrelated paths.
- [x] Freeze both invocation cases and verify the renamed skill is missing before implementation.
- [x] Refresh admission and catalog metadata, rename the skill and sync path, then check both modes and remove the verified old install.

Rollback by reverting the rename commit and refreshing the old path. Keep the résumé command independent.

### Rename evidence

- Routing went from 77/85 to 79/87 with all previous outcomes intact. Admission scored 10.18. All 26 focused tests and Skill Creator validation passed. Existing budget and inventory failures persist (+2 loaded bytes, 25 inventory issues).
- Default mode improved a classifier from 3/4 to 4/4 on tuning and holdout. The first evaluation-only trial reported opening the holdout and miscounted a false positive. Moving that branch before experiment setup gave a fresh evaluator 3/4, with unchanged holdout access time and target.
- Scoped refresh installed the new skill. The Codex and Claude paths match the source, and the old name is absent from both live catalogs.
