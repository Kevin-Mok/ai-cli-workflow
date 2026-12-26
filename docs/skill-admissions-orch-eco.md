# `orch-eco` N-worker orchestrator skill — PASS (2026-12-25)

Explicit user request for an `orch-eco` skill: the current session becomes the
orchestrator of `opendesign/deepseek-v4.1-flash-eco` subagents. It fans out,
never implements one itself, reruns every done-check, merges one branch at a
time and reports. Sizing was retuned the same day on the user's direction:
default 1 worker, `swarm` capped at 3, `zerg` at 10x swarm (30), machine cap 20.

Description 200 B, body 3473 B; value 4, uniqueness 1, cost 136.825, score
6.578. Closest: `existing:handoff-sa` (1214 eco workers and orchestrator
verification, but plan-card order and one worker by default), `existing:plan`
(writes worker cards, never runs them) and `existing:metaprompt-run` (prompt then
execute); none owns a user-sized eco fan-out, swarm/zerg modes or an
orchestrator-only no-code role. Eco is the named model, so ordinary `sa`
free-first fallback does not apply.

Frozen trigger case `orch-eco-swarm` added; lexical routing 73/81, no
regression (same 8 pre-existing misses). The ledger entry lives in
`docs/skill-admissions-current-main.json` because the compact
`docs/skill-admissions.md` block is at 19.9 KB of its 20 KB cap. The stale
`web-handoff` body cost was refreshed in the same pass so the admission suite is
green again.
