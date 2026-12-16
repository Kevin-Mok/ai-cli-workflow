# Review forwarded job alerts offline

Run the pilot with decoded alert bodies, locally supplied employer snapshots and a fictional applicant profile. Open the private report to see which employer captures support manual review, which facts need clarification and which roles fall outside scope.

## Run the synthetic example

From this checkout, use Python 3.9+ on Linux or macOS. Choose a new owner-only output directory outside the checkout. The CLI creates it when absent.

```sh
python3 src/forwarded-intake.py --out /tmp/example-forwarded-pilot --sources test/fixtures/forwarded/employers.json --applicant test/fixtures/forwarded/applicant.json --as-of 2025-06-01T12:00:00Z --alerts test/fixtures/forwarded/linkedin.html test/fixtures/forwarded/linkedin-reminder.txt test/fixtures/forwarded/indeed.md test/fixtures/forwarded/indeed-reminder.txt
```

A fresh run reports eight occurrences, six new provider IDs, two roles for manual review, two exclusions and two holds. Repeating the command in a new process reports zero additions. Open the printed `forwarded-report.json` path locally. It contains the report mode, source basis and evaluation time. The two synthetic review roles include one supported priority and one ordinary manual review with evidence gaps.

The example clock matches the dated fixtures. Omitting `--as-of` uses the system clock, so old fixture captures become stale. The CLI emits a JSON summary on stdout and diagnostics on stderr. `--plain` uses ASCII diagnostics.

## Inputs and decisions

- **Alerts.** Supply UTF-8 HTML, Markdown or plain text. Use job-title links followed by company and location, a company/location line separated by a middle dot or bullet, or labeled `Company:`, `Location:` and optional `Requisition:` lines. A plain-text card can put its title on the line before its direct URL. Separate plain-text cards with a blank line. The pilot recognizes direct LinkedIn job-view IDs and Indeed viewjob keys. It strips tracking and handles wrapped board paths and keys. Apply, login, unsubscribe and redirect links provide no candidate identity. Other layouts may require manual review or yield zero recognized IDs.
- **Provenance.** Each provider-qualified ID retains its cleaned board URL and extracted fields per digest fingerprint. The report stores a SHA-256 of each supplied body and its format. Mail headers, raw mail bodies, tracking parameters and attachments are outside the report. A conflicting title, company, location or requisition on replay puts that alert on hold.
- **Employer snapshots.** Supply a JSON array shaped like `employers.json`. Each object provides employer, title, location, requisition when available, direct ATS detail URL, open status, capture timestamp with offset and full plain-text or HTML description. The `company`, `title` and `location` fields must agree after whitespace and case normalization. An alert with a requisition requires the same employer requisition. A unique open Greenhouse or Lever detail captured within the preceding 24 hours can resolve a role. Missing, inconsistent, duplicate, closed, future or stale sources remain on hold. The URLs are compared locally.
- **Description.** The normalized text and SHA-256 remain visible next to extracted responsibilities, required and preferred qualifications, level, experience, graduation window, work model, authorization and compensation. The fixture headings show the supported format. Empty sections mean unknown. The source version hashes the normalized text together with its canonical URL, employer, title, location and requisition. The capture timestamp is recorded separately.
- **Eligibility.** The pilot requires evidence of entry-level software duties, an allowed location and a matching authorization statement. Explicit seniority and mandatory people management are exclusions. The applicant file supplies a graduation year and documented software experience in months. Full-time and internship months are separate. An explicit employer statement must permit internships before they can cover a minimum. A post-graduation rule requires documented `postGraduationMonths`. Unknown durations, ambiguous credit or month-specific graduation windows need clarification. Preferred qualifications do not decide eligibility.
- **Approved evidence.** Start with an empty `reviews` list to obtain the current source version. An explicit role review binds that version and canonical source ID to exact material quotes from `required` or `responsibilities`. Each mapping names an approved evidence ID, independent work ID and SHA-256 of the exact UTF-8 evidence statement. Both the evidence and its mapping need explicit approval. Two different quotes supported by two different pieces of work receive `supported` priority. Unmatched material lines are listed as gaps and eligible roles remain available for ordinary manual review. The fixture profile demonstrates the schema.
- **Replay.** Every invocation reevaluates all stored identities against the supplied snapshots and applicant file, even when the digests are unchanged. A changed description yields a new source version and withholds the old mappings. The output is private and atomically replaced under a local file lock. Use a separate directory for an independent run.

## Smoke check

**Action** — Run the example twice. In a disposable copy of `employers.json`, change one line in the first description and run the same digests and applicant file against that copy.

**Expected** — The second and changed-description runs add zero IDs. The edited posting has a different source version and no accepted mappings from its prior review. Restore the original synthetic snapshots to reproduce the original report. This workflow ends with a manual review report. It performs no live vacancy check, PDF rendering, account access or delivery.
