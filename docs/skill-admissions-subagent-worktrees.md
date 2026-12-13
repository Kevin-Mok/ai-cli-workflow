# Subagent worktree exception rule — PASS (2026-12-12)

Captain's explicit instruction after reviewing 2026 practitioner reports on
parallel coding agents: each writing subagent gets its own Git worktree on a
fresh branch, without git stash, with one-branch-at-a-time merges plus tests and
removal/prune after merge. The old ask-first worktree rule stays verbatim for
every other case; the new line only carves out parallel subagent writers and
routes the procedure to the `xqc-swarm` skill. Closest precedents:
rule:pull-rebase-push (carves a standing authorization into an existing ban)
and existing:xqc-swarm (owns the fan-out procedure). Frozen case: swarm-subagents.
Value 4, uniqueness 2; rule 121 UTF-8 bytes, estimated description 30.25 tokens,
body 0 bytes/0 tokens, weighted cost 30.25, score 33.06. Public rule text only.
Ledger cap reached, so this PASS is recorded here and linked from the main
admissions file.
