# Pull-rebase when upstream is newer — PASS (2026-12-12)

Captain's explicit instruction after two non-fast-forward push rejections
(`fbcaabb`, `3303018`) left verified commits unpushed; the old rule kept local
commits intact with no resolution path. Closest precedents:
rule:lean-admission-rule (recorded PASS before adding) and
existing:delivery (owns push cadence, not divergence resolution). Frozen
case: instructions-edit — a non-fast-forward push always triggers
`git pull --rebase`, conflict resolution preserving both sides, re-verification,
then push; never a force-push shortcut. Value 5, uniqueness 2; rule ~330
UTF-8 bytes, estimated description ~82.5 tokens, body 0 bytes/0 tokens,
weighted cost 82.5, score 17.27. The same edit carves the standing
authorization into the existing no-rebase line rather than weakening it.
Public rule text only; no new skill, routing change, or private import.
Ledger cap reached, so this PASS is recorded here and linked from the main
admissions file rather than appended to its JSON block.
