Captain, run these checks from the trial lane. No sudo required.

sha256sum -c proof/sha256.txt

**Expected:** Six `OK` results.

jq -r '[.manual_seconds,.assisted_seconds] | @tsv' proof/verification.json

**Expected:**
```text
12.689768406	19.539821217
```

jq -c '[.manual_outcome,.assisted_outcome,.valid_time_savings]' proof/verification.json

**Expected:**
```json
["hold","hold",null]
```

**Verified.** Both WELLSTAR reviews reached **hold**. Codex recorded the first decision in **12.690 seconds** before viewing the draft. Reviewing the existing PDF took **19.540 seconds**. Both passes used the same frozen posting and 138 approved claims. The draft’s author had used additional sources, the second pass had prior exposure, and no independent human baseline was observed. The timings establish no valid savings estimate.

**Use.** The technical evidence supports further review. Current Canadian work location, ongoing work authorization and Eastern business-hours availability still need owner confirmation.

**Implemented.** Saved the [trial result and supporting proof](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/trial/result.md) in this lane. No application was submitted.