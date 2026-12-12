# Web search standing allowance — PASS (2026-12-12)

Explicit user request; value4, uniqueness2. Closest precedents are
existing:lean-admission-rule (only JSON-whitelisted standing rule),
existing:last30days (web research survivor) and existing:ai-workflow-doctor
(instruction audits); none owns search permission or quality policy.
No substitute: `dot_config/opencode/opencode.json` now carries the
`websearch` allow permission (harness level), while this AGENTS.md rule
stops agents re-asking or abandoning search after one transient failure
(evidence: an OpenCode session's first websearch was cancelled; the retry
succeeded).
Measured rule addition to `dot_codex/AGENTS.md`: 263 UTF-8
bytes/65.75 recurring tokens; body0, weightedcost65.75, score15.21.
Trigger-first wording; no skill or trigger-routing change. Frozen
instructions-edit case; catalog/triggers unchanged. The canonical file
already exceeds the historical 9KB/150-line budget before this addition;
this explicit user-directed addition is a disclosed exception, not a
budget-compliance claim. Recorded before adding; the main ledger file is
12 bytes under its 20000-byte test cap, so this verdict lives in a
satellite file per the `skill-admissions-prompt-zip.md` pattern.
