# Konrad requirement-to-evidence scorecard

**Decision for private review — hold.** Kevin meets the stated graduation requirement. The employer identifies this as a Toronto hybrid role. Kevin’s ability to attend the office and his answer to the required Canadian work-authorization question are unverified. The employer gives no weekly office schedule, graduation-year cutoff, minimum professional tenure or explicit sponsorship decision rule. [Official requisition 5893240003](https://www.konrad.com/careers/job/software-developer-entry-level_5893240003)

## Seven listed qualifications

The ratings describe evidence visible on each résumé. **Direct** means a concrete example supports the qualification. **Partial** means a material element lacks evidence. **Gap** means the résumé supplies no relevant example. Ratings are editorial and carry equal weight here. They do not predict a hiring decision.

| Konrad qualification | Existing web résumé | Tailored draft | Evidence and remaining question |
|---|---|---|---|
| Graduate of CS or a related program | Direct | Direct | U of T, St. George, Computer Science Specialist, 2024. Source F1. |
| Programming and CS concepts | Direct | Direct | Both explain interval merging. The draft shows how the algorithm avoids double-counting concurrent sessions. R111-Y01. |
| Understand a web app end to end | Direct | Direct | The baseline links CMS data, web pages and a contact API. The draft follows a browser event from a course page through HTTP validation to a PostgreSQL insert. R002-Y02/Y04/Y08/Y09. |
| HTTP, DOM, TLS/SSL and web servers | Partial | Direct | The draft shows an HTTP status after persistence, browser scroll and menu event handling, and Nginx terminating HTTPS and proxying the request. These are examples of fundamentals. R002-Y02, R079-Y03, R031-Y01. |
| Database design, queries and optimization | Partial | Partial | The baseline names SQLite and persistence. The draft demonstrates schema design and a real aggregate SQL view. No query plan, index selection, or SQL tuning result is documented. Application-level caching receives no credit for query tuning. R002-Y05/Y06. |
| Interpersonal skills and frequent team communication | Partial | Partial | The Kogito onboarding guide shows written communication for other developers. Live collaboration, feedback exchanges and communication frequency remain unevidenced. F2. |
| Initiative and commitment to quality | Partial | Partial | Explicit mobile regression tests cover successive state changes. Tests demonstrate care with edge cases. The record does not establish who initiated the work. R087-Y03. |
| **Total** | **3 direct, 4 partial** | **4 direct, 3 partial** | Same seven qualifications, with no wholly unsupported row. |

## Day-to-day work

| Employer expectation | Draft evidence | Assessment |
|---|---|---|
| Develop web and mobile applications | Course tracking from browser to database and persistent React Native onboarding. R002-Y02/Y08/Y09, R087-Y01. | Direct for both platforms. Client delivery at enterprise scale is unverified. |
| Write maintainable, testable, efficient software with others | Mobile state-transition tests, report-cache reuse and open-source contributions. R087-Y03, R111-Y07, F2. | Partial. No measured speedup or detailed team process. |
| Participate in code review and test changes | Streak regression tests cover consecutive setbacks. The Red Hat record identifies contributed PRs. R087-Y03, F2. | Partial. Authorship of a PR does not establish reviewing peers’ code, and test-suite breadth is unknown. |
| Investigate tools and share findings | Onboarding guide explains development practice. F2. | Gap for a specific technology investigation followed by sharing its findings. |
| Communicate across the team | Kogito developer guide explains setup, debugging, testing and contributions. F2. | Direct for written developer communication. Team-wide reach and other communication formats are unverified. |

## Claim provenance and disclosure

- **F1.** The sprint confirms 2024 U of T CS and two years of internship experience in aggregate. The archived general résumé confirms the degree, contact details, NTCharts freelance role and Red Hat engineering internship dates. The Red Hat interval is presented separately from the aggregate. [Archived résumé data](../../resume-benchmark/baseline-spec.json)
- **F2.** The archived résumé and local Kogito contribution ledger corroborate the engineering work and onboarding guide. In the ledger at commit 2102fc7, operator PR 875 is the onboarding guide and Helm charts PR 3 is the PostgreSQL persistence change. Only the local ledger was inspected. [Local contribution ledger](/home/kevin/coding/red-hat-contributions/RED-HAT-CONTRIBUTIONS.md)
- **Project claims.** The evidence receipt preserves each selected record’s repository, commit, file, blob, author and disclosure label. The event endpoint and SQL schema were inspected together. The mobile tests contain the named transition cases. The Nginx configuration includes the TLS listener and proxy destination. Docker Compose identifies the application, CMS and database services. [Claim records](proof/claims.json)
- **Private draft only.** The bank marks the course prototype (R002) and mobile tracker (R087) as “Local review.” Their evidence supports the wording, but Kevin has not cleared these project descriptions for employer disclosure. The bank marks R031, R079 and R111 selections as previously public-reviewed. [Bank disclosure policy](/home/kevin/coding/portfolio-site/.local/job-search/2026-12-09-resume-bullets/bullet-bank.md)
