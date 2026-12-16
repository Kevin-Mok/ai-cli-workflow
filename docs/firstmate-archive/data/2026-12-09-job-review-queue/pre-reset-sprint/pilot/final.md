Captain, run these from the [pilot directory](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot). No sudo needed.

python3 pilot.py --json | jq -c '{paired_roles,seeded_targets,independent_targets}'

**Expected**
```json
{"paired_roles":0,"seeded_targets":3,"independent_targets":0}
```

python3 pilot.py --json | jq -c '.pdf_counts'

**Expected**
```json
{"manual":{"approved":0,"draft":0,"missing":0,"unassessed":3},"assisted":{"approved":0,"draft":0,"missing":0,"unassessed":3}}
```

jq -c '.coverage.revisedBankDraft' proof/intuit-verification.json

**Expected**
```json
{"adjacent":9,"direct":6,"gap":7}
```

**Verified.** The offline Intuit benchmark and worksheet smoke test passed. Intuit’s revised one-page draft directly covered 6 of 22 requirements, up from 5, with nine verified claim bindings. All three sprint roles were seeded. **No paired human decisions were measured, so user-time savings remain unknown.** Konrad’s 17-second model review was part of its 297-second packet exercise. [Results and proof](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot/result.md)

**Use.** Freeze Konrad’s full employer posting and each role’s reference grades before timing. Affirm and WELLSTAR already have frozen employer inputs. The worksheet measures elapsed and human-active time separately through Kevin’s decision. [Pilot protocol](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot/protocol.md)

**Implemented.** Saved a private [six-trial worksheet](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot/worksheet.json) and [offline scorer](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/pilot/pilot.py) for paired timing, evidence accuracy, PDF readiness and discovery provenance.