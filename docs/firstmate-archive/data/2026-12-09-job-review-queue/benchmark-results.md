# Private résumé comparison

The revised draft directly supports 6 of 22 posting items. The published baseline and initial bank draft each directly support 5. All three are readable, selectable, one-page US Letter PDFs. Kevin can compare the changes locally before making a manual decision.

| Version | Direct | Adjacent | Gap |
| --- | ---: | ---: | ---: |
| Current AI + Web Dev | 5 | 11 | 6 |
| Initial bank draft | 5 | 9 | 8 |
| Revised bank draft | 6 | 9 | 7 |

The denominator comprises 12 responsibilities and 10 qualifications, with one rating per item. The revision improves the direct count while leaving seven gaps. Nine previously public-reviewed bank claims appear verbatim in the revised draft. Two wordings with insufficient source support were excluded. Full eligibility and any application decision remain with the owner.

- [Role, decision notes and local drafts](resume-benchmark/benchmark-report.md)
- [Exact posting wording, evidence references and gaps](resume-benchmark/comparison.json)
- [Source, selections and claim-level provenance](resume-benchmark/benchmark-manifest.json)
- [Independent local verification](benchmark-verification.json)
- [Offline forwarded-alert result](intake-rehearsals/synthetic-plnbvsjk/receipt.json) and [actual target source binding](benchmark-source-proof.json)

The real target came from the owner-supplied employer URL. The separate forwarded-email pilot used synthetic templates. One direct HTTP request supplied the exact employer body used by every draft and replay. Matching required the body hash and employer requisition. A local replay reproduced claim selection, extracted text, word positions and page pixels. Raw PDF bytes varied. Five source/claim changes held. The second posting was deferred under the conservative budget projection.

From this private task directory, `python3 verify-benchmark.py` independently verifies the stored outputs without contacting the employer. The stage receipt and report include the generation steps. No private inputs or PDFs belong in a Git or chat update.
