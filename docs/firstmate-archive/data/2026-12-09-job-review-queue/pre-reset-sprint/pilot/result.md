# Three-role decision pilot

**0 of 3 paired decisions measured.** All three roles were supplied before the sprint. Each arm has three unassessed PDF outcomes, and none has a recorded owner approval. Human-active time, elapsed time to decision, and comparative evidence accuracy are unmeasured. The blind discovery workflow was not exercised on real listings.

| Seeded role | Frozen employer input for later paired review | Trial status |
| --- | --- | --- |
| Affirm Software Engineer I, Backend · 8222698003 | [Exact employer ATS response](inputs/affirm-posting.json). The archived listing uses internal requisition P-BE-L4-NA-27. | Both unrun |
| Konrad Software Developer (Entry Level) · 5893240003 | [Official-page check](../konrad/proof/posting.json). No full frozen employer body located for this role in the lane. Leave on hold before timing. | Both unrun |
| WELLSTAR / PatientSERV Junior Software Developer · URnVV0S4yQ | [Exact employer response, saved as text](inputs/wellstar-posting.txt). | Both unrun |

The prepared role-specific drafts and scorecards are separate work products. The Konrad lane recorded a 17-second model first pass and a 297-second packet exercise that **includes** that first pass. They have different endpoints, overlap, and neither measures Kevin’s decision time. Both are excluded from the paired worksheet. [Konrad timing receipt](../konrad/proof/timing.json)

## Historical Intuit control

The existing offline verifier exited 0 on the saved official Intuit Software Developer 1 posting, Toronto, requisition 24615. The matching employer response was captured at 03:50:58 UTC on December 10. Source classification was owner-supplied. The verifier made zero additional employer requests. This run checked existing artifact bytes and recorded layout measurements; it did not rerender the historical PDF or recheck vacancy status. [Fresh verifier output](proof/intuit-verification.json) · [Historical benchmark and local drafts](../../resume-benchmark/benchmark-report.md)

| Requirement coverage | Direct | Adjacent | Gap |
| --- | ---: | ---: | ---: |
| Published baseline | 5 | 11 | 6 |
| Initial bank draft | 5 | 9 | 8 |
| Revised bank draft | 6 | 9 | 7 |

Across the same 22 items, retry/backoff evidence added one direct match. The revised draft retained seven gaps. The verifier rebound nine previously reviewed claims, checked selectable text on one Letter page, matched draft/replay text and the stored semantic and raster fingerprints, and passed five changed-input hold controls. This establishes provenance and technical draft quality. A human still needs to judge role fit and PDF readiness.

## Use and proof

Follow the [paired protocol](protocol.md), copy [worksheet.json](worksheet.json) alongside the original, and run [pilot.py](pilot.py) on that copy. The scorer uses the standard library plus Poppler for an approved PDF. Both arms must receive the same hash-pinned files. Only a logged owner decision stops a completed trial; timeouts remain visible. The JSON report separates decision agreement, wall and active time, requirement judgments, claim accuracy, PDF readiness and origin.

[Current machine-readable results](proof/pilot-status.json) · [Synthetic smoke receipt](proof/smoke.txt) · [Smoke exercise](smoke.py). The synthetic paired timings, discovery receipt and approved sample PDF only exercise scoring. No actual trials use those values.
