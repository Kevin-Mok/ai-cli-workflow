# Reusable script skill — PASS (2026-12-19)

Explicit user request: a `reusable-script` skill that fires whenever a script
file is created (shell, Python, Node/JS/TS, PowerShell), including application
script files, so scripts ship with usage/help, safe argument parsing, sane
defaults, dry-run/rerun safety, exit codes, environment/dependency checks and a
real smoke test. Description 206B, body 3246B; value 4, uniqueness 2, cost
132.65, score 7.539. Closest: `existing:cli-output` (CLI presentation only) and
`existing:fish-alias` (shell shortcuts); neither owns script engineering.
Frozen case `reusable-script-cli` added; 63->64 cases, lexical proxy exact
56->58.
