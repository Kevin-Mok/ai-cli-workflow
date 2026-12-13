# Changed-files table rule — PASS (2026-12-13)

Explicit user request. Rule text, 77B = 19.25 estimated recurring tokens; body cost 0.
Value 3, uniqueness 2, score 41.6. Closest: `references/delivery.md`
(Handoff Format: three verification commands, Verified, Implemented) and the
caveman reply rule in the same list. Gap: neither asks for a per-file line
count; the 2026-12-13 session reported commits without a file table. Local
lesson only; no private data.

A first 167B wording was rejected by `tests.test_ai_workflow_contract`: it put
the combined instruction bytes 87 over `MAX_ACTIVE_INSTRUCTION_BYTES`. The
budget was kept and the rule shortened to fit.
