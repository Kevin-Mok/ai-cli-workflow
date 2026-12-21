# `plan-metaprompt` combined skill — PASS (2026-12-21)

Explicit user request to combine `plan` and `metaprompt`. One session ran both by
hand and needed rules neither parent has: which report format wins, which model
wins, where the prompt is saved in plan mode, and testing a pasted plan's claims
before planning from it. Description 142B, body 1769B; value 3, uniqueness 1,
cost 79.725, score 8.780. Closest: `existing:plan` (writes plans, compiles no
prompt), `existing:metaprompt` (compiles prompts, writes no plan) and
`existing:metaprompt-run` (prompt then run, no plan). The skill loads both parents
and copies neither. Frozen trigger case `plan-metaprompt-paste` added; lexical
routing 66/72 to 67/73 with the same six misses.
