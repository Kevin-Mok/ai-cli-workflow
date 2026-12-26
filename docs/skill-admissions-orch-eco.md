# `orch-eco` N-worker orchestrator skill — PASS (2026-12-25)

Explicit user request for an `orch-eco` skill: `orch-eco N` makes the current
session the orchestrator of N `opendesign/deepseek-v4.1-flash-eco` subagents. It
fans out exactly N real shards, never implements one itself, reruns every
done-check, merges one branch at a time and reports.

Description 186 B, body 2791 B; value 4, uniqueness 1, cost 116.275, score
7.740. Closest: `existing:handoff-sa` (1214 eco workers and orchestrator
verification, but plan-card order and one worker by default), `existing:plan`
(writes worker cards, never runs them) and `existing:metaprompt-run` (prompt then
execute); none owns a user-sized explicit-N eco fan-out or an orchestrator-only
no-code role. Eco is the named model, so ordinary `sa` free-first fallback does
not apply.

Frozen trigger case `orch-eco-swarm` added; lexical routing 73/81, no
regression (same 8 pre-existing misses). The ledger entry lives in
`docs/skill-admissions-current-main.json` because the compact
`docs/skill-admissions.md` block is at 19.9 KB of its 20 KB cap. The stale
`web-handoff` body cost was refreshed in the same pass so the admission suite is
green again.
