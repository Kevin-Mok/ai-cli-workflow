# `recap` whole-conversation recap skill — PASS (2026-12-20)

Explicit user request for a recap covering status, the most recent work, the
overarching work of the entire conversation and the open loops. Description 308B,
body 2889B; value 4, uniqueness 1, cost 149.2, score 6.031. Closest:
`existing:work-done` (date-range GitHub commit summaries), `existing:context-handoff`
(resume brief after interruption and artifact to continue) and `existing:next-tasks`
(proposes future work). None reads the running conversation and answers "where are
we" with status, biggest lane, unresolved loops and proof. Closest competitor
`existing:cto-jarvis` reports finished sessions, not the live thread. Scope is
deliberately conversation-only and read-only, so it does not become an audit.
Frozen trigger case `recap-session-status` added; lexical routing 66/72 with all
65 prior matches preserved.
