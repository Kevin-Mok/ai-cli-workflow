# Zoho alert to employer posting and résumé pilot | 2026-12-10

Three records selected from the saved Zoho extraction, not a new mailbox read. Application destinations came from hrefs on public employer job pages; no forms were opened, and no information was submitted. Employers showed apply links at check time. That does not verify the application forms themselves. The emails did not provide employer requisition numbers, so title/employer/location matches are labeled accordingly.

## Intuit | Software Developer 1 | LinkedIn 4484414902
- Employer posting: https://jobs.intuit.com/job/toronto/software-developer-1/27595/102521439744
- Direct application: https://intuit.avature.net/externalCareers/JobApplication?pipelineId=24615
- Strong match by exact title, employer and city, not a cross-verified requisition. Intuit lists its other Toronto Developer 1 opening with an explicit team suffix. Trust employer for work arrangement: three Toronto office days per week, versus the alert's on-site label. C$94,000–127,000.
- DataX builds tax-document acquisition in the TurboTax assistant. Work includes agent orchestration and tools, upload/import UI, changes across services, retries and fallbacks, telemetry, AI quality evaluation, review, testing, release, and secondary on-call. Needs 0–2 years (internships count), CS or equivalent, software fundamentals, one supported language (Python, TS/JS, or Java/Kotlin), REST, lifecycle and review experience, unit testing and good collaboration.
- Strong portfolio evidence: React acquisition-adjacent UI, validated CMS and revalidation REST integration, repeatable Whisper processing, Python ingestion checkpoints, and JavaScript retry/backoff. Do not claim production agent evaluation, tax-document classification, or telemetry experience.
- Evidence bank: R079-Y01/Y03, R127-Y01/Y04/Y08, R111-Y02, R125-Y02, and Apache Kogito operator PR #822. Draft: /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/zoho-linkedin-resume-pilot/kevin-mok-intuit-resume.pdf.

## Citi | Junior Developer | LinkedIn 4489599326
- Employer posting: https://jobs.citi.com/job/mississauga/junior-developer/287/103241899376
- Direct application: https://citi.wd5.myworkdayjobs.com/2/job/Mississauga-Ontario-Canada/Junior-Developer_261007699-1/apply
- Strong match by exact title, employer, city and hybrid work mode, not a cross-verified requisition. Do not substitute Citi's separate Junior Developer (Java) posting. C$79,320–110,680.
- Operations Workbench builds a cloud-native workflow and case management system. Duties include implementing, testing and deploying features, pairing, Scrum and coordination with developers and QA. Needs 1+ year hands-on development, Agile and diverse-team experience, Java or Angular or React, enterprise application development and maintenance, Kubernetes/Docker, event-driven messaging, relational databases, API security and CI/CD familiarity; finance exposure is desirable.
- Strong overlap: Kogito Java/Go and deployment regression, Kubernetes/Helm, PostgreSQL and Kafka chart integration, React delivery and the validated event/API prototype. Enterprise app experience is supported through contributions, not long-term ownership; do not claim enterprise Kafka operations or capital-markets experience. Posting does not explicitly say internships count.
- Evidence: Apache Kogito operator PRs #822 and #875, Kogito Helm PRs #3 and #4, R079-Y03, R002-Y02/Y05/Y06, R127-Y01/Y04 and previously verified Docker Compose bullet from the Konrad sprint. Draft: /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/zoho-linkedin-resume-pilot/kevin-mok-citi-resume.pdf.

## McKesson | Associate ServiceNow AI Developer | LinkedIn 4500258854
- Multiple active employer listings share the same title and location, including JR0157779 and JR0157778; cannot resolve from the saved alert fields.
- Employer posting, example JR0157779: https://careers.mckesson.com/en/job/mississauga/associate-servicenow-ai-developer/733/104317340288
- Direct application to that example requisition only: https://mckesson.wd3.myworkdayjobs.com/External_Careers/job/CAN-ON-Mississauga/Associate-ServiceNow-AI-Developer_JR0157779/apply
- Work covers ServiceNow JavaScript and AI workflow configuration, REST integrations, LLM/RAG features, logs, testing, documentation and release. It accepts 0–2 years, including relevant internships/projects, but asks for foundation in ServiceNow or an equivalent enterprise low-code platform. JavaScript/REST/testing fit; no matching low-code evidence established. Hold; no résumé draft.

## Decision for Firstmate
- Keep the canonical employer posting URL and the direct application href separate. Extract hrefs without opening forms. Never promote a title match where multiple requisitions survive; record candidates with their IDs and mark unresolved.
- Both drafted PDFs render on a single US Letter page and have selectable text. The posting checks and local artifacts are not a production rollout. No new Codex workers, commits, mailbox reads, outreach, or applications. The pilot measures feasibility, not application-prep time saved.
