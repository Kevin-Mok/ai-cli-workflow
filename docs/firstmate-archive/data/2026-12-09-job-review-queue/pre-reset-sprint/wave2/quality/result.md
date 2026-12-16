# Wave-one résumé audit

**Review WELLSTAR first, Konrad second, Affirm third. All three PDFs require Kevin’s approval before use.** The ranking weighs published eligibility, strength of demonstrated work, and what Kevin would still need to confirm. It uses the saved employer postings. The dates lane owns chronology.

| Priority | Eligibility and evidence | Decision for Kevin |
|---|---|---|
| 1. WELLSTAR PatientSERV, Junior Software Developer | Canada-remote, welcomes internships and accepts TypeScript or Python. The ConfigMap bug fix with a regression test and SQLite read/update code directly address maintenance and relational data. The product runs primarily on C#/.NET. | Review first if working from Canada, ongoing Canadian work authorization and Eastern Time business hours are feasible. Keep SQLite and TypeScript explicit. Leave C#, SQL Server and healthcare experience off the résumé. |
| 2. Konrad, Software Developer (Entry Level) | CS graduate meets the stated education criterion. A browser event flowing through validation into PostgreSQL and a grouped SQL view directly show web fundamentals. No graduation-year window appears in the capture. | Confirm the answer to the present/future sponsorship screen and ability to attend the Toronto office. Approve both the course prototype and mobile tracker descriptions individually. Both carry the bank’s **Local review** label. |
| 3. Affirm, Software Engineer I, Backend | Remote Canada posting 8222698003 accepts internship experience. The Helm, Python checkpoint and regression-test examples support component-level backend work. The employer specifically asks for experience launching backend systems at scale. The supplied evidence leaves that requirement open. | Confirm residence in AB, BC, MB, NB, NL, NS, ON, PE or SK and the answer to the present/future sponsorship screen. Treat as a stretch unless Kevin can describe a specific launch, his responsibility and its scale. |

### Exact edits for the next approved revision

**1. WELLSTAR.** Keep the ConfigMap regression and the contact-form validation example. The weakest project bullet combines SQLite recovery with an unrelated sentence about skipping conversation text. Replace the entire “Indexed SQLite records …” bullet with:

> Indexed usage records by session ID and timestamp in SQLite. On restart, checked each saved session against its snapshot and updated stale records with parameterized SQL.

The implementation creates `usage_session ON usage(sid,at)`, compares stored and actual snapshot stamps, and executes `UPDATE sessions SET stamp=? WHERE id=?`. These are concrete SQL operations. The parser skips conversation bodies while processing logs. That fact alone cannot establish patient-data handling, and the workflow paragraph supports documenting an AI-assisted process only. Keep “Documented.” [Storage evidence R111-Y03](../../wellstar/proof/claims.json) · [Portfolio engineering record](/home/kevin/coding/portfolio-site/lib/resume-data.ts:343)

**2. Konrad.** The first course-prototype bullet has the most consequential wording problem. It implies every accepted event was stored. In the pinned source the handler validates the event, awaits `recordEvent`, then returns 202. The store returns early when Supabase is unconfigured. If Kevin clears this project, replace the entire bullet with:

> Built a Next.js endpoint that validates course slugs and visitor IDs and writes accepted events to PostgreSQL when storage is configured.

Keep the reporting-view bullet. It counts recorded page views, clicks and lead events and uses `NULLIF` for zero page views. The evidence supports aggregation and division-by-zero handling. Keep the mobile project only with separate clearance. If either project stays private, remove its entry **and** the corresponding reference in the summary. If both stay private, use this summary and one previously public-reviewed project example:

> Computer science graduate with experience building React interfaces, validating API requests and contributing to Kubernetes deployment tools.

> **Toronto Zoo Blog | Next.js, TypeScript** — Validated contact submissions and returned a structured error when storage was unavailable. Added a token-protected endpoint to refresh cached content by tag.

The fallback loses direct mobile and PostgreSQL-view evidence. Keep the Red Hat contributor guide as evidence of written communication. [Konrad claim receipts](../../konrad/proof/claims.json) · [Fallback evidence R127-Y03/Y04](../../wellstar/proof/claims.json)

**3. Affirm.** The fourth Red Hat bullet about the contributor guide is credible but the least persuasive backend example. Fold it into interview notes and keep the checkpoint/restart tests directly below Red Hat. Give the marketplace bullet a verifiable engineering detail:

> Capped concurrent listing expirations at five in a Python background job and queued a Discord board refresh after saving each expired listing.

The code uses `asyncio.Semaphore(5)` and marks the board for refresh after persistence. Five is a configured limit. Measured throughput, uptime and on-call ownership remain unverified. Keep the chart integrations and same-size file rewrite tests. Wave one recorded 16 passing ingestion tests, and this audit inspected the cited test cases. [Marketplace and ingestion records](../../affirm/proof/project-evidence.json) · [Wave-one test receipt](../../affirm/proof/python-tests.txt)

### PDF evidence

Fresh `pdfinfo` and `pdftotext -layout` checks show one unencrypted, untagged US Letter page per draft, readable contact text, recognizable bullets and intact section headings. Word bounds from `pdftotext -bbox` are in points from the top left of a 612 × 792 page.

| Draft | Extracted words | Left / top / right / bottom text bounds | Layout observation |
|---|---:|---|---|
| [WELLSTAR](../../wellstar/resume.pdf) | 281 | 55.7 / 46.1 / 558.0 / 631.5 | Contact details share the role line. The workflow and education sections both extract on page one. |
| [Konrad](../../konrad/konrad-resume.pdf) | 292 | 54.7 / 44.7 / 557.3 / 643.5 | Long technology labels sit beside project names. All four project blocks extract in order with layout preserved. |
| [Affirm](../../affirm/resume.pdf) | 283 | 55.4 / 55.5 / 556.6 / 659.1 | Distinct experience, project and education sections. Adequate right and bottom clearance for the long technical bullets. |

Fresh page renders showed readable bullets and section rules, with no visible overlap or clipping. All fonts are embedded and have Unicode maps. Konrad is the smallest-looking of the three and leaves about two inches below the last line. Increase its body type by one point at the next render and keep the one-page limit. Its GitHub and LinkedIn URLs extract as text but have no embedded link annotations. Add link annotations to those two visible URLs. In default text extraction its graduation year precedes the school name. Put school, program and year in one text flow in the next export. The other two drafts need no layout repair for readability. These checks cover local PDF extraction and rendering only. Employer ATS import is untested.

### Source trail

All 27 wave-one project-claim records matched the private index and local Git commit author and blob, covering 23 distinct claims. I also read the implementation at the cited revisions. For the Konrad correction, compare `ads-prototype@b9fca0be` files `app/api/ads/events/route.ts` and `lib/store.ts`. The WELLSTAR SQL is in `track-codex-sessions@33ce9ed0:src/codex_time/incremental_storage.py`. The Affirm concurrency limit and refresh order are in `stb-mkt@41c5595a:cogs/stbmarket/tasks/listing_expiry.py`. Previously public-reviewed material still requires approval for the final wording and employer.

The [WELLSTAR posting receipt](../../wellstar/proof/posting.json), [Konrad posting receipt](../../konrad/proof/posting.json) and [Affirm posting capture](../../affirm/posting.json) establish the screening criteria. The [private bullet bank](/home/kevin/coding/portfolio-site/.local/job-search/2026-12-09-resume-bullets/bullet-bank.md) records the project evidence and disclosure labels. The [Red Hat contribution ledger](/home/kevin/coding/red-hat-contributions/RED-HAT-CONTRIBUTIONS.md) identifies operator PRs 826, 874 and 875 and Helm PRs 1–4.
