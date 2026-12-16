# WELLSTAR PatientSERV · Requirement-to-evidence scorecard

**Keep for technical review.** Two independent examples carry the strongest weight. Kevin fixed a configuration parser and added regression tests during his Red Hat internship. In a separate Python project, he designed SQLite indexes and used bound SQL updates to reconcile records after restart. Both address work PatientSERV describes. Canadian work eligibility and availability for Eastern Time overlap still require Kevin’s confirmation.

### Eligibility

| Posting criterion | Assessment | Basis |
|---|---|---|
| Junior, full-time position | Matches target | The employer labels the role entry level. It involves feature work, bug fixes and mentorship in the Billing Solutions Group, initially on PatientSERV. |
| Internship and graduation | Matches published terms | The employer expressly welcomes recent graduates with co-op or internship development experience, names personal projects as another qualifying route, and gives no minimum years, post-graduation employment minimum or graduation-year cutoff. Kevin completed U of T Computer Science in 2024. His approximately two years of internships count as internships. The Red Hat role shown is one selected placement. |
| Canada and time zone | Confirm with Kevin | Fully remote anywhere in Canada, with expected Eastern Time business-hours overlap. The narrative and structured country field both support Canada-wide eligibility. Current work location and schedule are unconfirmed. |
| Ongoing legal eligibility | Confirm with Kevin | The employer asks this as a required screening question. University attendance, a telephone area code and a Toronto time zone do not establish the answer. |

### Engineering fit

| Employer criterion | Assessment | Evidence and limits |
|---|---|---|
| Build and maintain web features in one accepted language | Demonstrated | The posting accepts Python, TypeScript, Angular, C# or .NET. Kevin’s TypeScript freelance work covers shared plan configuration and an edge-runtime bug. His Next.js contact API validates requests and his Python session reader resumes from checkpoints. R079-Y01/Y02/Y07, R127-Y03, R111-Y02. |
| Query and manage relational data | Demonstrated | In Codex Session Analytics, Kevin added an index on session ID and timestamp, read stored session stamps and updated them with bound parameters. R111-Y03 and the source detail below. Separate private corroboration includes typed tables and a grouped conversion-rate view in PostgreSQL (R002-Y05/Y06, local-review only). |
| Diagnose existing code, test fixes and support secure releases | Demonstrated for debugging, regression tests and endpoint access control | Red Hat’s Kogito ConfigMap fix preserved embedded equals signs and added a regression case. His Next.js refresh endpoint validates the token and requested cache tags. Direct experience remediating health-system security findings remains unverified. Red Hat PR 874 and R127-Y04. |
| Use AI coding tools and evaluate output | Supported | The documented Codex/Claude Code workflow includes test-first changes, human review and regression checks. Its privacy-conscious companion example is a Python parser that skips conversation bodies. These examples support the workflow and data-minimization claims. The patient-data rule is an employer constraint. No clinical-data experience is claimed. R111-Y04 and workflow sources below. |
| Work with peers, document decisions and share knowledge | Supported | At Red Hat, Kevin contributed to an existing operator via pull requests and wrote the guide to local setup, debugging, tests and pull-request submission. Direct experience on a distributed PatientSERV-style team is unverified. Red Hat PR 875. |
| C# and .NET in the current product | Ramp-up gap | The team primarily develops in C#/.NET. No direct implementation evidence appeared in the verified bank. TypeScript and Python independently satisfy the published one-language criterion. |
| SQL Server, ASP.NET WebForms and Entity Framework | Asset gaps | No direct examples found in the supplied evidence. SQLite demonstrates SQL fundamentals. PostgreSQL is additional relational experience. Neither establishes Microsoft SQL Server or T-SQL experience. |
| AWS or Azure exposure | Limited evidence | The existing portfolio describes Terraform configuration for EC2. This review did not independently verify that infrastructure or a cloud migration, so the draft makes no cloud-provider claim. |
| Optional shareable work sample | Available for consideration | The résumé uses previously public-reviewed project claims. No sample was attached or uploaded. |

### Evidence key

- The exact employer response returned HTTP 200. Its structured record identifies WELLSTAR, Junior Software Developer, job code `job_20261125160531_NSXPCO54TJ6JBODT`, and country `CA`. The employer lists November 25, 2026 as the posting date and February 23, 2027 as its structured validity date. The latter is not a guaranteed closing date. [Capture receipt](proof/posting.json) · [Official posting](https://wellhealthtechnologiescorp.applytojob.com/apply/URnVV0S4yQ/Junior-Software-Developer)
- Claim IDs resolve to the supplied private evidence index. The ten records used in this review matched the local Git commit author and blob. Two local-review-only PostgreSQL claims appear solely in this private scorecard. [Claim records](proof/claims.json)
- The SQLite schema, indexes, reads and parameterized updates are in `track-codex-sessions@33ce9ed0f8f2:src/codex_time/incremental_storage.py`, lines 228–271. Storage and ingestion are separate examples within the same project.
- Red Hat references are in `~/coding/red-hat-contributions/RED-HAT-CONTRIBUTIONS.md` (PRs 874, 826 and 875) and `~/coding/portfolio-site/lib/resume-data.ts` (redHatCloudExperience). The same portfolio file records the AI workflow under linuxConfigProject and lists AWS Infrastructure Practice under awsEngineeringProject. The local workflow instructions in `~/linux-config/dot_codex/AGENTS.md` specify regression checks and test-first changes. The saved portfolio résumé supplies contact details, education and the selected work dates. [Baseline record](../../resume-benchmark/baseline-spec.json)

**Provenance:** Kevin supplied the WELLSTAR link. It is a manual seed and contributes zero discoveries. This assessment is limited to the published requirements and inspected evidence.
