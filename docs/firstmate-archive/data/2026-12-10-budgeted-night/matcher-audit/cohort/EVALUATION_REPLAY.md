# Offline evaluation replay

This check runs the forwarded report with a fictional eligible applicant and posting. Four one-variable mutations show which facts change eligibility, identity or evidence priority. No fixture contains an actual applicant claim or live requisition.

From the job checkout, run:

```sh
python3 -B ../matcher-audit/cohort/evaluation-gap-probe.py
```

The report should prioritize the positive for manual review with two independent, version-bound approved claims. Tenure alone leaves the at-scale variant on hold. A known year outside the exact mandatory cohort excludes the role. A stale exact requisition stays held when a different same-title requisition is fresh. Withdrawing one approval removes that claim and leaves ordinary manual review. Compare the output with [saved results](evaluation-gap-results.json).

## Evidence needed for a scorable actual positive

- Save a complete, open official posting from a route supported by the gate under test. Bind the employer, title, location, exact canonical requisition, observed capture time and description hash. Require a fresh receipt at the fixed replay time and preserve the original mandatory/preferred sections. Find the exact alert-to-posting link and resolve contradictory aliases before scoring.
- Record the applicant facts needed by this specific description as approved evidence. These include qualifying dates and type of experience when tenure is required, internship credit when the posting allows it, a documented graduation year when the posting specifies one, and location or work authorization when the real gate requires it. For any scale requirement, obtain evidence of the exact work context and scale. Generic tenure and adjacent technical claims do not establish it.
- Freeze the expected label and source-backed rationale before running the matcher. For a forwarded supported positive, provide two genuine approved claims from distinct works mapped to distinct verbatim requirement or responsibility quotes, bound to the same posting version and claim hashes. Record the actual report state and reasons.
- A production READY evaluation additionally needs a genuine accepted record in the production queue, matching fresh employer observation, current version-specific eligibility and fit approvals, and a locally validated PDF with manifest hashes. The existing automated preparation path requires a matching Lever observation. Score this only when the real gate has produced and verified its packet. A positive forwarded manual review does not establish production READY.

These five synthetic cases supplement the audit. They do not alter the frozen 45 leads, score an actual applicant or estimate false READY and missed-good rates.
