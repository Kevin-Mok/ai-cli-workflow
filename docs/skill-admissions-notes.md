# Skill admission notes

Dated rule admissions recorded beside the structured ledger in
[skill-admissions.md](skill-admissions.md).

- Conditional-policy routing — PASS 2026-10-22: V5 U1; router1250B/312.5t, body0, cost312.5, score3.52; replaces standing procedures; closest existing:ai-workflow-doctor, existing:context-handoff.
- Push-after-commit rule — PASS 2026-12-13: 80B=20tok; V2 U1; score25.0; closest delivery.md, commit-plan-push.
- Execution-efficiency rule — PASS 2026-12-15: ~900B=200tok; V3 U2; score66.7; closest using-superpowers, dispatching-parallel-agents; gate blocked by pre-existing failures (sync-vetted-skills 16 stale, test_skill_admissions 1/7 fail, trigger-eval 54/61); verdict recorded by hand.
- Web-AI prompt docs rule — PASS 2026-12-16: web-AI prompts under docs/, other prompts under prompts/; ~120B; V2 U1; high score; gate manual, existing calibration tests pre-existing blocked.
- Discord bridge probe rule — PASS 2026-12-16: live jarvis test claude and jarvis test opencode after bridge changes, Claude haiku medium, OpenCode 1214; ~200B; V3 U2; high score; gate manual, existing calibration tests pre-existing blocked.
- `rea` glossary rule — PASS 2026-12-18: `rea` means https://github.com/morluto/rea (REA: Reverse Engineer Anything); 78B=19.5tok; V3 U2; score41.0; evidence: user request plus one misread in session ses_d756c7900ffeiKG0cYkCWI2mst, which treated `rea` as the SaucyBot source repo; closest `sa`, `lc`, `agents.repo` lines; no duplicate in AGENTS.md, references, or vetted-skills; AGENTS.md already over BUDGETS.json before this add, with 5 trim tests failing pre-change; gate manual.
- Plan-artifact save rule — PASS 2026-12-18: Plan-mode plans, metaprompts, and similar prompt or plan artifacts are saved under `plans/`, `prompts/`, or `docs/`, never only in chat or a harness plan directory; 176B=44tok; V4 U1; score20.45; closest `metaprompt`, `context-handoff`; evidence: OpenCode Plan-mode plan stayed in chat; feedback entries 2026-12-16 and 2026-12-14.
