# Reusable-script skill value pass

## Purpose and observable outcome

Make `dot_agents/skills/reusable-script/SKILL.md` produce a verified script from a
bare `script` request: add a claim-done checklist, an installed-name rule, an
explicit exit-code map, a machine-output assertion rule, and a "when not to
script" boundary. Observable outcome: the skill body carries five rules that each
trace to a recorded failure, all three repo gates stay green, the live copy
matches the repo, and the exemplar script stops lying about its own name.

## Context and scope

- Target: `dot_agents/skills/reusable-script/SKILL.md` (desc 264 B, body 4018 B,
  79 lines, weighted cost 166.45, score 6.0078 at baseline).
- Gates: `./scripts/trigger-eval --check` (baseline 69/77 = 89.61%, micro F1
  93.75%, PASS); `python3 -m unittest discover -s tests -p test_skill_admissions.py`
  (only the pre-existing stale set: postmortem-memory-fix, plan, handoff-sa,
  img-gen); `./scripts/sync-vetted-skills --check` (must not list reusable-script).
- Admission records: `docs/skill-admissions.md` ledger entry,
  `docs/skill-admissions-reusable-script.md`,
  `dot_agents/skills/lean-instructions/references/vetted-skills.md` (table row +
  calibration JSON `description_sha256`).
- Exemplar: `scripts/executable_ai-setup-post` + `tests/test_ai_setup_post.py`
  (failure 1 residual: docstring usage and epilog still say
  `executable_ai-setup-post`).
- Non-goals: no new `script` skill (lean gate DENY, duplicate), no `cli-output`,
  `fish-alias` or `postmortem-memory-fix` behavior duplicated, description edit
  avoided unless a gate needs it.

## Assumptions and decisions

- Description stays byte-identical (264 B): it already carries the `script`
  token, so trigger accuracy cannot regress and recurring cost does not grow.
- Candidate A (minimal additive diff) is the beam winner if it keeps every rule
  at the lowest body cost; B (Gate→Write→Verify rewrite) and C (flag-table
  examples) are measured but expected to cost more lines/bytes for the same rules.
- Exit `1` is forbidden for bad input; runtime failures use `3`; interrupt `130`.

## Checklist

- [x] Baseline three gates and record numbers.
- [x] Add "before you claim done" checklist (7 items, one command/observable each).
- [x] Add installed-name, exit-code map, machine-output assertion rules.
- [x] Add "when not to write a script" and name the adjacent skills.
- [x] Recompute bytes, weighted cost, score.
- [x] Update the three admission records with measured values.
- [x] Re-run all gates; revert description edit if accuracy drops.
- [x] Apply live, diff live vs repo, smoke the exemplar (help/bogus/missing-file/tests).
- [x] Fix the exemplar's installed-name residual and assert it in the test.
- [x] Commit touched files only, fetch-rebase-push, report diff table.

## Risks and rollback

- Description drift would spend recurring tokens and risk routing; keeping it
  byte-identical removes that risk. Body-only changes roll back with
  `git revert` of the single commit.
- Protected dirty state: `aliases/key_aliases.tmpl`, `aliases/key_dirs.tmpl`,
  `dot_config/opencode/opencode.json` (pre-existing), untracked `docs/command-code.md`,
  `os`, `subprocess`, `sys` — never staged.

## Verification

- Automated: three gates above, plus `python3 -m unittest tests.test_ai_setup_post`.
- Manual: `./scripts/executable_ai-setup-post --help` names `ai-setup-post`;
  `--bogus` exits 2; `--from-file /nope` exits 2; `--plain` glyph-free;
  live copy byte-identical to repo.

## Progress and evidence

- Baseline: desc 264 B, body 4018 B, 79 body lines, cost 166.45, score 6.0078;
  trigger 69/77 (89.61%), micro F1 93.75%, PASS; admission test failed only on
  the four pre-existing entries; vetted check did not list `reusable-script`.
- Candidates (same description, so same routing): minimal additive diff chosen
  (5681 B / 108 body lines / 208.03 cost); Gate→Write→Verify 5796 B / 113;
  examples-first flag table 6292 B / 118.
- Final: desc 264 B (unchanged), body 5681 B, 108 body lines, cost 208.025,
  score 4.8071 (value 4, uniqueness 2). +1663 body bytes = +415.75 on-demand
  estimated tokens; 0 recurring-token change.
- Gates after edit: trigger 69/77 (89.61%), micro F1 93.75%, PASS; admission
  test green except the same four pre-existing stale entries; vetted check
  296 sources / 17 pre-existing missing-stale, `reusable-script` absent.
- Live: `~/.agents/skills/reusable-script/SKILL.md` byte-identical to repo;
  `~/scripts/ai-setup-post` byte-identical to `scripts/executable_ai-setup-post`.
- Smoke: `ai-setup-post --help` exit 0 and usage says `ai-setup-post`; `--bogus`
  exit 2; `--from-file /nope` exit 2; `python3 -m unittest tests.test_ai_setup_post`
  10 tests OK (was 7).
- Review note: description deliberately untouched, so no rollback of a
  description edit was needed. Unverified: real-model triggering (the trigger
  gate is a lexical proxy, as its own output states).
