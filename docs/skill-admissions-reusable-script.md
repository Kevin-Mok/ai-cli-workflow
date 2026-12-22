# Reusable script skill — PASS (2026-12-19)

Explicit user request: a `reusable-script` skill that fires whenever a script
file is created (shell, Python, Node/JS/TS, PowerShell), including application
script files, so scripts ship with usage/help, safe argument parsing, sane
defaults, dry-run/rerun safety, exit codes, environment/dependency checks and a
real smoke test. Description 206B, body 3246B; value 4, uniqueness 2, cost
132.65, score 7.539. Closest: `existing:cli-output` (CLI presentation only) and
`existing:fish-alias` (shell shortcuts); neither owns script engineering.
Frozen case `reusable-script-cli` added; 63->64 cases, lexical proxy exact
56->58.

## 2026-12-22 edit — `script` trigger and task-to-script lane

Same candidate refreshed, no new skill: a bare `script` request already lands in
script engineering, so a separate `script` candidate would be a duplicate of
`reusable-script` (lean gate DENY). Changes: description now carries the `script`
trigger and the "turn a repeated task into a repo script" job; body adds a short
task-to-script section (capture the real invocation, `executable_<name>` under
`scripts/`, smoke run, `tests/test_<name>.py`, `refresh-config`, diff table).
Measured after edit: description 345B, body 4018B, weighted cost 186.7, score
5.356. Precedents `existing:cli-output`, `existing:fish-alias`; frozen case stays
`reusable-script-cli`. Generated `scripts/executable_ai-setup-post` + `tests/
test_ai_setup_post.py` (7 tests) as the first output of this lane.

## 2026-12-22 edit — claim-done checklist and verified script contract

Same skill, no new candidate and no `script` skill: the lean gate DENies a
separate `script` skill as a duplicate of this one. Four recorded failures
drove five additions:

1. Name mismatch — a script stored as `scripts/executable_ai-setup-post`
   installed as `ai-setup-post` while `argparse(prog=...)`, the header usage and
   the `--help` epilog still said `executable_ai-setup-post`; `--help` lied.
   Rule: name the CLI for the command users type, not the stored file.
2. A missing `--from-file` input exited 1 where the contract reserves 2 for
   usage/validation errors. Rule: explicit exit map, `0`/`2`/`3`/`130`, never
   `1` for bad input and never `0` on a failure path. The exemplar already
   returned 2; the missing/malformed-input item was untested, so the rule is now
   asserted in `tests/test_ai_setup_post.py`.
3. A `--plain` mode leaked emoji because the marker swap was hand-written,
   not asserted. Rule: assert `--plain` glyph-free and `--json` parseable in a
   test.
4. No claim-done checklist existed, so verification was improvised per task.
   Rule: a seven-item "before you claim done" checklist, one command or
   observable result each.

A fifth addition records the boundary: one-off commands, alias-only shortcuts
(`fish-alias`) and pure test fixtures do not earn a script. Adjacent skills are
named, not duplicated: `cli-output` (presentation), `fish-alias` (shortcuts),
`postmortem-memory-fix` (future failure records).

Description unchanged at 264B, so recurring cost and the `script` trigger are
untouched. Measured after edit: body 5681B, 108 body lines, weighted cost
208.025, score 4.8071 (value 4, uniqueness 2). Calibration
`description_sha256` stays
`811389539be54b18e5e1a7e153dddca026784ccb34d55875f23684173ae81f48`.
Candidates compared before choosing: minimal additive diff (chosen, 5681B/108
lines), Gate→Write→Verify rewrite (5796B/113) and examples-first flag table
(6292B/118). All three kept the same description and every rule; the cheapest
won. Gates: trigger 69/77 exact (89.61%), micro F1 93.75%, PASS; admission test
green apart from the four pre-existing stale-cost entries; vetted check does not
list `reusable-script`.
