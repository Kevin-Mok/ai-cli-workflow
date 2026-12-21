# `user-doc` feature-testing documentation skill — PASS (2026-12-20)

Explicit user request for a `user-doc` skill that writes a simple, specific
testing doc for one feature, with usage close to the current workflow, a smoke
test, expected output and instructions to open the doc in a Markdown viewer.
Description 147B, body 2275B; value 4, uniqueness 2, cost 93.6, score 10.681.
Includes `agy` and `opendesign` workflow fast paths. Closest:
`existing:smoke-test-capture` (maintains the shared
`docs/smoke-tests.md` checklist), `existing:work-done` (writes a period commit
summary document) and `existing:reusable-script` (script help/verification
contracts); none writes a feature-specific usage/testing doc with viewer steps.
The skill defaults to `docs/<feature>-testing.md`, preserves the shared checklist
boundary, reads real workflow sources, verifies safe smoke checks and opens the
result through `github-preview.nvim` in Neovim (`<F8>` toggle, `<F9>` restart). Frozen trigger
case `user-doc-feature` added; lexical routing 65/71 with all 64 prior matches
preserved.
