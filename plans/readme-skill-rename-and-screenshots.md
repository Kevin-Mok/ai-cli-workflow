# Rename `readme-recruiter-sync` to `readme` and add screenshot capture

## Scope

- Rename the tracked skill `dot_agents/skills/readme-recruiter-sync/` to
  `dot_agents/skills/readme/`, and the helper `scripts/executable_readme-recruiter-sync`
  to `scripts/executable_readme`.
- Give the skill a screenshot step: when the audited repo has a visible surface,
  capture 2-3 real, highest-value screenshots, store them as `assets/<kebab-name>.<ext>`
  at the repo root, and reference them with relative paths near the top.
- Enforce honest image handling in the helper gate: broken image references fail;
  when images exist the hero must appear before setup-heavy sections; no image is
  never an error, only an advisory.
- Capture 2-3 real screenshots of this repo's own surfaces into `assets/` and embed
  them in the root `README.md`.
- Re-freeze the synthetic routing chain for the renamed skill (user approved):
  only the `readme-recruiter-sync` name in the active case chain changes, then the
  measured baselines are regenerated with a non-decreasing threshold.

## Assumptions

- The screenshot policy is "capture when a visible surface exists"; repos without
  one stay text-only and report capture as unavailable.
- User-selected asset convention: `assets/<name>.<ext>` with relative links.
- Historical records stay untouched: `plans/*`, `docs/postmortem/*`,
  `benchmarks/trim/*` snapshots unrelated to the active chain, `feedback.log`,
  `tasks/lessons.md`, and postmortem sources.
- Pre-existing check failures are recorded before the change and are not claimed
  as fixed: `scripts/trim-benchmark --check` (AGENTS byte/line budgets),
  `scripts/sync-vetted-skills --check` (17 stale/missing calibration entries),
  and the failing suites listed in Verification Evidence.

## Checklist

- [x] Baseline evidence captured (test/CLI failures before the edit).
- [x] Skill directory moved; `SKILL.md`, `agents/openai.yaml`,
      `references/readme-contract.md` updated for the new name and screenshot rules.
- [x] Helper gated: rename, env var `README_SKILL_DIR`, image checks, advisory when
      no images exist.
- [x] Active routing chain renamed and baselines regenerated; pinned test constants
      updated to measured values.
- [x] `BUDGETS.json`, `vetted-skills.md`, `docs/skill-admissions.md` and the
      `fish-alias` precedent updated.
- [x] Docs and prompts updated: root README, `dot_agents/skills/README.md`,
      `dot_codex/references/documentation-and-config.md`, `docs/smoke-tests.md`,
      `docs/cli-output-inventory.json`, `prompts/enable-personal-context-for-dev-choices.md`,
      `docs/ai-proficiency-metaprompt.md`, `docs/metaprompt-selection-handoff.md`.
- [x] Real screenshots captured into `assets/` and embedded in the root README.
- [x] Live apply via scoped `chezmoi apply` after `refresh-config` stopped on
      unrelated `gh-fix-ci` drift; stale live copies and the old Claude symlink removed.
- [x] Checks re-run; results compared to baseline.

## Risks, Edge Cases, And Rollback

- Frozen benchmark chain: only the renamed case string changes. If measured
  accuracy drops below the previous value, stop and report instead of lowering it.
- `docs/skill-admissions.md` must stay under 20000 bytes after the ledger edit.
- Screenshot capture touches the live desktop; close every window it opens and
  never capture private content (tokens, private repos, personal notes).
- Rollback: `git revert` the commit; chezmoi re-applies the previous names after
  `refresh-config`.

## Verification Evidence

Baseline and final commands:

- `python3 -m unittest discover -s tests -p test_skill_admissions.py`
- `scripts/trigger-eval --check`
- `scripts/trim-benchmark --check`
- `scripts/sync-vetted-skills --check`
- `python3 -m unittest tests.test_trigger_eval tests.test_vetted_skills tests.test_ai_workflow_contract tests.test_cli_emoji_skills tests.test_skill_cull_contract`
- `bash -n scripts/executable_readme`; `scripts/executable_readme --help`
- `scripts/executable_readme <repo>` on this repo
- Live: `~/.agents/skills/readme/SKILL.md`, `~/.claude/skills/readme` symlink,
  `~/scripts/readme` executable, old paths gone

Pre-change failures (recorded 2026-12-23): 16 failures and 2 errors in the suites
above, including `test_every_ranked_candidate_has_one_distinct_public_id`,
`test_live_inventory_and_current_active_snapshot_do_not_drift`,
`test_active_keep_list_labels_are_valid_and_cases_unchanged`, three
`sync-vetted-skills` terminal-output failures, and one journal echo error.

Post-change results (2026-12-23):

- `test_skill_admissions.py`: 7 tests OK.
- `tests.test_trigger_eval` and `tests.test_skill_cull_contract`: pass.
  `tests.test_ai_workflow_contract` keeps only its two pre-existing failures
  (`test_push_policy_is_consistent_in_active_workflows`,
  `test_root_instruction_files_are_compact_routing_layers`).
- Combined suite: 15 failures and 2 errors, all present in the pre-change list;
  `test_active_keep_list_labels_are_valid_and_cases_unchanged` now passes.
- `scripts/trigger-eval --check --plain`: Exact-set 72/80 (90.00%), Accuracy gate PASS.
- `scripts/trim-benchmark --check --plain`: still FAIL on pre-existing AGENTS
  byte/line budgets; no skill budget error.
- `scripts/sync-vetted-skills --check --plain`: 230 source entries, 17
  missing/stale (same count as before the edit).
- `scripts/executable_readme .`: `pass_no_change`, exit 0, no screenshots advisory.
- Negative gate probes in `/tmp` produced `capture: ... missing path` and
  `hierarchy: Hero screenshot appears after setup-heavy sections`.
- Live apply: scoped `chezmoi apply` created `~/.agents/skills/readme` and
  `~/scripts/readme` after `refresh-config` stopped on unrelated
  `gh-fix-ci` drift; stale `readme-recruiter-sync` copies were removed only
  after a byte-identical diff against the committed old source; `bash
  scripts/executable_link-claude-skills` replaced the Claude symlink with
  `~/.claude/skills/readme -> ~/.agents/skills/readme`.
- Screenshots: `assets/ai-pace-dashboard.png` 1540x940 (98 KB) and
  `assets/readme-skill.png` 1340x940 (173 KB), both under the 3 MB LFS line.
  Visual content was not machine-verified (no vision in this model); review the
  rendered README manually.

## Review Notes

- Rename is mechanical; screenshot capture is new behavior and needs a manual check
  in `docs/smoke-tests.md`.
