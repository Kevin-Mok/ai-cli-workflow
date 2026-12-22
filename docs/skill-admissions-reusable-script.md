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
