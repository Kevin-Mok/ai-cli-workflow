# Discord output skill — PASS (2026-12-17)

Explicit user request: a `discord-output` skill inspired by `cli-output` for
scannable Discord/Jarvis replies, alerts, webhooks and embeds. Description 170B,
body 3203B; value 4, uniqueness 2, cost 122.575, score 8.158. Closest:
`existing:cli-output` (terminal/script output) and `existing:web-handoff`
(public-safe cross-AI prompts); neither owns Discord markdown, emoji hierarchy,
line-bounded message splitting or mention-safe webhook posts. Frozen case
`discord-output-alert` added; 62->63 cases, lexical proxy exact 56. Applied to
the Claude usage alert (`#usage-alert`): bold status header, usage-level emoji
rows and `allowed_mentions: {"parse": []}`.
