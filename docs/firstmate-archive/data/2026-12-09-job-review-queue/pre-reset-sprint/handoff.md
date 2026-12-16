## Goal and Done Criteria
Goal: Use the remaining pre-reset window to test job-search automation on real postings and preserve a safe next step.
- DC1: Finish or stop every sprint worker before 11:49 Toronto.
- DC2: Produce three evidence-linked one-page test drafts.
- DC3: Reproduce handling of retired versus exact live requisitions.
- DC4: Compare manual and assisted decision times without overstating results.
- DC5: Leave discovery and intake improvements reviewable without changing production.

## Constraints
- No Codex restart on reset, submissions, employer contact, Apply clicks, production changes, commits or pushes. All PDFs are local drafts held for Kevin’s approval and eligibility checks.
- Preserve the overnight verified main `465a4ff8908e80d3a764c35acf612f83e367870d`. Keep supplied leads distinct from independent search results.

## Decisions
- Prioritize WELLSTAR, then Konrad, then Affirm General Backend as a stretch. No unproved .NET, SQL Server, Java coding or backend scale claims.
- Retain the engineering internship entry as documented in Kevin’s portfolio and archived résumé. Public PRs corroborate the work, not employment dates. Hold the later support entry and shared metrics until Kevin confirms them.

## Current State
- Eleven 6.2 Astra Ultrafast workers across two waves finished successfully. At 11:51 both units were inactive and none of the eleven recorded PIDs was visible. Weekly meter: 51% used before the sprint, 54% used at 11:51; shared and rounded. Reset listed for 11:54:10 Toronto.

## Evidence and Failed Attempts
- DC1 — met — exit readback → five exited by 11:48:28 and six by 11:48:52, all code 0 — [wave one](stop.json), [wave two](wave2/stop.json).
- DC2 — met — official employer details and PDF check → Konrad, Affirm Canada and WELLSTAR all rendered as selectable single Letter pages; not approved — [PDF checks](independent-pdf-checks.log), [claim edits](wave2/dates/result.md), [quality review](wave2/quality/result.md).
- DC3 — met — independent replay → 12/12; retired Canadian request RETIRED, exact Canada OPEN, same-title US sibling HOLD — [checks](independent-checks.log).
- DC4 — open — worksheet smoke passed; WELLSTAR operator passes both held, 12.690 s before draft and 19.540 s with prior exposure. No independent human or draft preparation time, so no savings estimate — [trial](wave2/trial/result.md).
- DC5 — met — saved discovery shortlist, external integration adapter and synthetic intake proof for review; no production release — [discovery](wave2/discovery/result.md), [integration](wave2/integration/result.md), [intake](wave2/intake/result.md).

## Artifacts
- [WELLSTAR draft](wellstar/resume.pdf), [Konrad draft](konrad/konrad-resume.pdf), [Affirm draft](affirm/resume.pdf).
- [Pilot protocol](pilot/protocol.md), [worksheet](pilot/worksheet.json), [adapter](wave2/integration/source_adapter.py).

## Blockers
- Kevin’s role-by-role eligibility and draft approval. The later support internship dates and metrics are unconfirmed. Human time and usefulness have not been measured.

## Ordered Next Actions
1. Owner: Charlie — Action: apply the precise claim changes in `wave2/dates/result.md` and `wave2/quality/result.md` to the three draft sources only — Expected: three defensible local drafts — Stop if: evidence contradicts a claim or Kevin has not approved distribution.
2. Owner: Kevin and Charlie — Action: record paired decisions in `pilot/worksheet.json`, then run `cd '/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot' && python3 pilot.py worksheet.json` — Expected: comparable times and corrections — Stop if: input hashes differ or approval is missing.

