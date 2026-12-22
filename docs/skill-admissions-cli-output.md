# CLI output UX skill — PASS (2026-12-14)

Explicit user request after `ai-pace` shipped flat, emoji-free output despite
`references/cli-and-shell.md`. Description 155B, body 2117B; value 4, uniqueness 2,
score 10.91. Refreshed 2026-12-19 for the Interactive TUIs/OpenTUI addition:
description 194B, body 3637B; cost 139.425, score 7.172. Closest: `existing:ai-workflow-doctor` (audits instructions) and
`existing:fish-alias` (shell shortcuts); neither owns script/CLI presentation.
Frozen case `cli-output-script` added; 60->61 cases, lexical proxy exact 54.
Frozen trigger case `cli-output-tui` added for the TUI/OpenTUI branch.

Refreshed 2026-12-22: the Interactive TUIs section moved to the new `tui` skill.
Description 173B, body 3111B; cost 121.025, score 8.263. The frozen case
`cli-output-tui` ("build a TUI for X") now expects `tui`, because the user
reassigned that job, not to make an edit pass.
