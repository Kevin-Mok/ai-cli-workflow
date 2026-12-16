Captain, these checks run from the Affirm working directory without sudo.

jq -r '.requisition_id' posting.json

**Expected:**
```text
P-BE-L4-NA-27
```

pdfinfo resume.pdf | awk '/^Pages:/ {print $2}'

**Expected:**
```text
1
```

jq -r '.error' proof/continuous-delivery-response.json

**Expected:**
```text
Job not found
```

**Verified.** Affirm’s Software Engineer I, Backend posting **8222698003** was open. The separate Canadian Continuous Delivery posting returned 404. The Backend role accepts internships, includes Ontario, and lists no graduation-year cutoff. Kevin’s current province and Canadian sponsorship needs remain unconfirmed. [Official posting](https://job-boards.greenhouse.io/affirm/jobs/8222698003)

**Use.** The [one-page résumé](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/affirm/resume.pdf) leads with Red Hat Helm work and Python regression testing. The [scorecard](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/affirm/scorecard.md) identifies the main technical gap: the reviewed evidence establishes backend development but leaves a production-scale launch unverified.

**Implemented.** Saved the [private result and proof](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/affirm/result.md) by 11:46 Toronto. All 16 Python ingestion tests passed from the cited commit, and every résumé line was present in the rendered PDF.