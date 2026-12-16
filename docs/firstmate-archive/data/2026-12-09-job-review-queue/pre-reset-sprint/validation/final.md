Captain, run these from the validation directory. They replay the saved evidence offline and require no sudo.

python3 -B replay.py --plain retired

**Expected** · exit 0
```text
RETIRED  expected=8181185003  requested_page=8181185003
```

python3 -B replay.py --plain canada

**Expected** · exit 0
```text
OPEN  expected=8222698003  requested_page=8222698003
```

python3 -B replay.py --plain wrong-country

**Expected** · exit 2
```text
HOLD  expected=8222698003  requested_page=8222697003
```

**Verified.** At 16:41 UTC, Affirm’s retired posting redirected to a generic board that returned HTTP 200. Its exact API record returned 404, and its ID was absent from all 224 board entries. The Canadian *Software Engineer I, Backend* posting matched across the page, detail API and board inventory. The US sibling shared its title and requisition code but had a different posting ID. All 12 tests passed and all 18 fixture hashes verified. [Retired posting](https://job-boards.greenhouse.io/affirm/jobs/8181185003) · [Canadian posting](https://job-boards.greenhouse.io/affirm/jobs/8222698003) · [US sibling](https://job-boards.greenhouse.io/affirm/jobs/8222697003)

**Use.** Replay these as point-in-time validation controls. A later availability decision needs fresh employer responses. Discovery credit is zero.

**Implemented.** Saved the dependency-free checker, fixtures and actual outputs privately in this lane. [Result](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/validation/result.md) · [Replay output](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/validation/proof/replay-output.txt) · [Test output](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/validation/proof/test-output.txt)