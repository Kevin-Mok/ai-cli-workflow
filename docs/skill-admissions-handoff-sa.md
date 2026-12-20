# `handoff-sa` plan-execution skill — PASS (2026-12-20)

Explicit user request for a `handoff-sa` skill that runs a written, git-tracked
plan through 1214 (`opencode-go/deepseek-v4.1-flash#low`) subagents, one card
per fresh `opencode run`. The current session orchestrates (Claude Code or
OpenCode), monitors and verifies each done-check. Description 145B, body
1582B; value 4, uniqueness 1, cost 75.800, score 11.873. Closest:
`existing:plan` (writes plans, never runs them), `existing:xqc-swarm`
(parallel-agent coordination, broad trigger, not plan-card execution) and
`existing:metaprompt-run` (prompt then run); none launches worker processes
per plan card or verifies done-checks. Ships with launcher
`dot_local/bin/executable_handoff-sa` and `tests/test_handoff_sa.sh` (4/4).
Frozen trigger case `handoff-sa-run` added; lexical routing 64/70, no
regression (description reworded once to stop stealing `swarm-subagents`).
