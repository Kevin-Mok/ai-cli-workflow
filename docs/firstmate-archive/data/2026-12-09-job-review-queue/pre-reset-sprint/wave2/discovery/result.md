# Three independently discovered engineering openings

Checked December 10, 2026, 16:48 UTC. **Review Affirm Streaming Infra first.** Two remote-Canada Engineer I postings explicitly accept internships. A Toronto data engineering role is a conditional third lead. All three have exact employer inventory and posting-detail matches. None states a graduation-year window. Canadian work authorization and current residence remain unconfirmed.

| Priority | Employer, ATS ID and requisition | Status and eligibility |
|---|---|---|
| 1 | Affirm · Greenhouse `affirm:8201471003` · JR104629 · [Software Engineer I, Backend (Streaming Infra)](https://job-boards.greenhouse.io/affirm/jobs/8201471003) | **Open on board, review.** Remote Canada explicitly includes Ontario. Prior backend work or internships qualify, with no numerical floor. Large-scale streaming ownership is a plus. |
| 2 | Affirm · Greenhouse `affirm:8208526003` · JR104673 · [Software Engineer I, Backend (Edge Traffic)](https://job-boards.greenhouse.io/affirm/jobs/8208526003) | **Open on board, technical stretch.** Same Ontario and internship eligibility. Edge networking experience can come from professional work or a substantial personal project. Infrastructure as code is also required. |
| 3 | Lyft · Greenhouse `lyft:8931413002` · 111328 · [Data Engineer](https://app.careerpuck.com/job-board/lyft/job/8931413002?gh_jid=8931413002) | **Open on board, eligibility hold.** Toronto hybrid, Monday, Wednesday and Thursday in office. The threshold is two years of backend or data engineering industry experience. Internship credit is unspecified. Confirm relevant months and commute before prioritizing. |

## Evidence fit

- **Affirm Streaming Infra.** R111-Y02 documents Python ingestion that checkpoints each file and verifies its boundary before resuming. R111-Y08 documents reconciliation of changed and pending files. The [wave-one Affirm evidence](../../affirm/result.md) also supports Kubernetes deployment through Helm and regression testing. These examples support ingestion correctness and operational recovery. Production-scale backend launch remains unproved. Kafka or SNS ownership is optional.
- **Affirm Edge Traffic.** The same Python and Kubernetes evidence applies. R029-Y03 documents a reproducible Docker validation environment. Specific ownership of edge networking and infrastructure as code remains unverified. Helm deployment alone cannot establish Terraform or CDN experience.
- **Lyft Data Engineer.** The 2024 Toronto CS degree meets the education requirement. R111-Y02 supports Python ingestion on the backend. D001-Y01 documents SQLite-backed data processing, and R029-Y03 documents Linux and Docker work. The bank does not establish the required duration in backend/data engineering, or direct experience with an orchestrator, streaming platform and non-relational database. Approximately two years of internships across roles is insufficient evidence of relevant tenure by itself.

## Source and duplicate checks

Retrieved the public [Affirm index](https://boards-api.greenhouse.io/v1/boards/affirm/jobs) and [Lyft index](https://boards-api.greenhouse.io/v1/boards/lyft/jobs?content=true). Filtered by role title and Canadian location, then compared board tenant, numeric ID, exact listing URL, title and location with each individual API record. All three hosted detail pages returned HTTP 200 with matching titles and canonical job IDs. The Lyft page uses CareerPuck, the destination published in Lyft’s own Greenhouse record. A public search snippet served only as a lead. Individual records are saved here for [Streaming Infra](stream-role.json), [Edge Traffic](edge-role.json), and [Lyft](lyft-role.body).

The supplied targets were Affirm general backend 8222698003, Konrad 5893240003 and WELLSTAR PatientSERV URnVV0S4yQ. Each contributes zero discoveries. The two newly surfaced Affirm roles have distinct team remits, ATS IDs and internal requisitions. Prior full-board captures may contain these rows incidentally. “New” means independently selected for review here, not first published or never indexed.

CSC Generation and Rose Rocket were already in earlier records. Stripe 8212517 still appeared in its index but required a start before December 1. Magnet One was omitted from the shortlist because its level is unspecified and direct server-side C# evidence is missing.
