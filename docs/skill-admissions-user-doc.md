# `user-doc` feature-testing documentation skill — PASS (2026-12-20)

Explicit user request for a `user-doc` skill that writes a simple, specific
testing doc for one feature, with usage close to the current workflow, a smoke
test, expected output and instructions to open the doc in a Markdown viewer.
Description 147B, body 1919B; value 4, uniqueness 2, cost 84.725, score 11.803.
Closest: `existing:smoke-test-capture` (maintains the shared
`docs/smoke-tests.md` checklist), `existing:work-done` (writes a period commit
summary document) and `existing:reusable-script` (script help/verification
contracts); none writes a feature-specific usage/testing doc with viewer steps.
The skill defaults to `docs/<feature>-testing.md`, preserves the shared checklist
boundary, reads real workflow sources, verifies safe smoke checks and opens the
result through `markdown-preview.nvim` (`<F8>`, restart `<F9>`). Frozen trigger
case `user-doc-feature` added; lexical routing 65/71 with all 64 prior matches
preserved.
