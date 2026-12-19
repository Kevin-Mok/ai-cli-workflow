# `plan` worker-plan skill — PASS (2026-12-19)

Explicit user request for a new skill named `plan` (chosen so plan mode
invokes it) that writes decision-complete repo plan files cheap workers
(ds-1214 / `opencode-go/deepseek-v4.1-flash#low`) can execute without making
decisions. Description 147B, body 2466B; value 4, uniqueness 1, cost 98.400,
score 9.146. Closest: `repo:coordinated-plan` (Dot/Firstmate-specific planning
cards), `existing:context-handoff` (long-task evidence and handoff) and
`existing:long-task-harness` (culled into context-handoff); none owns a generic
repo plan file with worker cards for cheap executors. Frozen trigger case
`plan-worker-repo` ("write the plan for X in plan mode") added. Name clash with
Claude's built-in `/plan` verified separately; fallback name is `plan-doc`.
