Captain, run these from the `wave2/quality` directory. No sudo is needed.

pdftotext -layout ../../wellstar/resume.pdf - | sed -n '/Indexed SQLite/,+1p'

**Expected:**

```text
• Indexed SQLite records by session and used parameterized updates to reconcile saved state
  after a restart. The parser kept usage metadata and skipped prompt and response text.
```

pdftotext -layout ../../konrad/konrad-resume.pdf - | sed -n '/Connected course landing/,+1p'

**Expected:**

```text
 • Connected course landing pages to an event API and a PostgreSQL store. The endpoint checks the
   course and visitor ID before recording an event and returning HTTP 202.
```

pdftotext -layout ../../affirm/resume.pdf - | sed -n '/Limited how many/,+1p'

**Expected:**

```text
 • Limited how many expiring listings an asynchronous worker processes at once and refreshed the
   market board when listings became unavailable.
```

**Verified.** All three PDFs render as one US Letter page with selectable text and no visible clipping. I matched 23 distinct project claims to the private evidence bank and local Git records. The main correction is Konrad’s persistence claim. Its endpoint can return HTTP 202 when PostgreSQL storage is disabled.

**Use.** All three drafts require Kevin’s approval. Review them in this order.

1. **WELLSTAR** has the strongest fit. The SQLite recovery work and Red Hat regression fix directly address the role. Confirm Canadian work eligibility and Eastern Time availability.
2. **Konrad** has strong web evidence. Correct the persistence claim, confirm Toronto hybrid availability and sponsorship status, and clear both private project descriptions. The audit includes replacement wording if either stays private.
3. **Affirm** is a stretch. Python and Kubernetes are well supported. The evidence leaves production-scale backend launch experience unverified.

**Implemented.** Saved the ranked audit, exact bullet edits and layout findings in [result.md](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/quality/result.md). Only the quality-lane report was edited.