# WELLSTAR Junior Software Developer decision trial

**Hold for owner review.** The Toronto Zoo Blog contact API and the Codex Session Analytics ingestion code support the posting’s TypeScript and Python requirements. Current Canadian work location, ongoing legal work eligibility and availability during Eastern business hours still need owner confirmation. Both passes reached the same disposition. Kevin’s decision and decision time are unobserved.

| Pass | UTC on 10 Dec 2026 | Elapsed | Decision |
|---|---|---:|---|
| Codex, before viewing the draft | 16:46:02.034–16:46:14.724 | 12.690 s | Hold |
| Same Codex session reviewing the wave-one PDF | 16:46:14.724–16:46:34.264 | 19.540 s | Hold |

**No valid time-savings estimate.** These are monotonic elapsed times to record a local operator decision, including tool use. The first pass was independent of the draft’s contents. No independent human participated. The second pass benefited from prior exposure to the role, and draft preparation time was outside both clocks.

## What the draft changed

| Decision point | Before viewing the draft | After viewing the draft |
|---|---|---|
| Web work and reliability | R003-Y03 and R127-Y03 support TypeScript web delivery. R121-Y10 supports authorization regression tests. | The draft surfaced relevant Python ingestion and privacy-conscious parsing (R111-Y02/Y04), plus a TypeScript compatibility fix (R079-Y07). |
| SQL and reviewed AI-assisted development | No direct SQL query example or validated AI coding workflow identified in the frozen claim text. | The draft asserts SQLite indexing, parameterized updates and a Codex/Claude test-and-review workflow. Those details required sources outside the frozen text. The assisted decision gave them no additional credit. |
| Eligibility and stack | Canadian work eligibility and Eastern overlap unconfirmed. The employer accepts TypeScript or Python and lists SQL Server exposure as an asset. | No change to the eligibility hold. No evidence of Microsoft SQL Server experience was established. |

## Controls and provenance

- The common task, recorded before timing, was to choose advance, hold or decline for owner review, cite supporting evidence and identify material gaps. Both passes used the same locally frozen employer posting and all 138 bank claims labeled “Previously public-reviewed.” The packet contains the normalized JobPosting description, capture metadata and claim provenance. Role selection, packet assembly and exposure to posting metadata occurred before timing.
- All four timing events carry the same packet SHA-256. The saved first decision was hashed before the draft text was extracted. The archived PDF is byte-identical to the original. The original employer response matches the SHA-256 in its wave-one capture receipt. This trial made no live posting request. [Common packet](proof/inputs.json) · [Capture receipt](../../wellstar/proof/posting.json) · [Event log](proof/events.jsonl)
- A **post-timing** comparison confirmed different inputs during *draft creation*. Eight of ten claim records from the original scorecard appear in the frozen packet. The two additional PostgreSQL records were for local review only and appeared in the scorecard. The original author also consulted source code for SQLite, portfolio records, contribution notes and workflow instructions. A draft claim outside the packet can therefore be supported elsewhere. Neither recorded decision was revised after this comparison. [Wave-one scorecard](../../wellstar/scorecard.md) · [Verification](proof/verification.json)
- For a human timing comparison, the missing controls are a timed owner decision recorded before draft exposure, a draft generated exclusively from the identical evidence packet, and a design that controls order effects. This single role supplies a diagnostic record only.

[First decision](proof/manual.txt) · [Assisted decision](proof/assisted.txt) · [SHA-256 manifest](proof/sha256.txt)
