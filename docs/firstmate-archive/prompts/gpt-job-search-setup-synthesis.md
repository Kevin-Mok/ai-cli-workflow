# GPT: synthesize the job-search setup

Reconcile two independent repository reports with the existing OpenClaw POC and résumé evidence. Produce a small, implementation-ready setup plan for an automated discovery-to-résumé loop with manual application submission.

## Attachment checklist

- [ ] Completed `Grok repository research` report from prompt 1.
- [ ] Completed `GPT independent repository research` report from prompt 2.
- [ ] Firstmate README: `/home/kevin/coding/firstmate/README.md`
- [ ] OpenClaw README: `/home/kevin/coding/openclaw/README.md`
- [ ] OpenClaw architecture: `/home/kevin/coding/openclaw/docs/openclaw-architecture.md`
- [ ] Master résumé variants: `/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md`
- [ ] Contribution evidence bank: `/home/kevin/coding/portfolio-site/docs/prompts/gpt-bullet-bank.md`

Identify missing inputs and mark affected decisions provisional. A remote model cannot inspect local paths without attachments or tools. If local access is available, read the additional exact source paths below; otherwise carry those inspections as explicit prerequisites, never as completed work.

## Required behavior

- Both email and non-X agent discovery provide fresh leads for technical and support roles. X is for repository discovery only; the separate existing X news feature is outside this job-search loop.
- Normalize, deduplicate, and evaluate eligibility before announcing a job. Separate `eligible`, `ineligible`, and `needs_review`; unknown facts are not proof of eligibility or ineligibility. Reuse the configured location/work-authorization and other hard requirements rather than inventing personal criteria.
- Send an initial Discord alert before fit scoring, then enrich that same canonical job thread with a 1–10 score, evidence, explanation, tailored résumé, PDF validation, and review/application outcomes.
- Generate a position-specific résumé for every eligible job. A low score, support-role category, or batch limit must not silently remove eligible jobs; queued, blocked, or deferred jobs need durable reasons and continuation.
- Applications remain manually submitted. Do not implement, install, configure live services, send messages, or submit applications in this synthesis task.

## Method

1. Compare report overlap, disagreement, stale claims, and missing evidence. Re-check consequential repository/license/maintenance/API claims against current primary sources. Do not settle contradictions by vote. Give a confidence level and a falsifiable check for each uncertain recommendation.
2. Inspect existing OpenClaw functionality. Local inspection targets: `src/core/openclaw-browser.ts`, `src/db/store.ts`, `src/discord/review-plan.ts`, `src/cli.ts`, `package.json`, `config/openclaw.example.json5`, relevant tests, and setup docs, relative to `/home/kevin/coding/openclaw`. Map each required behavior to an existing symbol/command, an extension, or a gap. Distinguish current code from successful live behavior; Gmail delivery and authenticated LinkedIn must be proven rather than assumed.
3. Keep SQLite as canonical state and Discord as a reconstructible projection unless inspected evidence establishes a concrete reason to change this. Prefer existing ingestion, browser, dispatch, and résumé mechanisms over new services or generic orchestration layers. Respect Firstmate's supervisor/worker and delivery boundaries.
4. Define one canonical job identity using provider IDs/canonical URLs and a conservative fallback. Preserve all source observations and versions; specify how changed or reopened postings differ from duplicates. Re-check freshness before tailoring without erasing prior work.
5. Specify durable per-stage progress: source/eligibility → initial-alert delivery → fit result/evidence version → résumé inputs/artifact → validation → Discord attachment → review/manual-apply outcome. Persist thread/message/artifact identifiers, attempts, timestamps, errors, and input versions using the smallest extension of the existing store. Define retries, rate-limit backoff, reconciliation after ambiguous delivery, and restart behavior. Do not claim exactly-once external delivery without proving it. Repeated ingestion or restart must not knowingly duplicate alerts, threads, or completed PDFs.
6. Define an auditable 1–10 scoring rubric for technical and support roles. Map requirements to supported résumé/project evidence, weight relevant skills and experience, and record gaps plus confidence separately. Handle missing or stale evidence explicitly. A score ranks fit; it is not a probability of getting hired or a hidden eligibility test.
7. Define the Codex handoff for each eligible job: canonical job ID/URL, company/title, full job description and observation date, eligibility decision/evidence, score/rubric/explanation, requirement-to-claim evidence links, same-job Discord thread reference, and private output/state destinations. Have agents verify additional project claims from authorized source/commit/test evidence with contribution attribution; a directory, README, or AI-generated bullet is not proof of personal authorship or a measured result. Preserve a resumable blocked record when a required input is missing.
8. Preserve the portfolio's PDF system. Local targets: `lib/resume-data.ts`, `lib/resume-master-all-variants.md`, `docs/prompts/gpt-bullet-bank.md`, `docs/resume/resume-generation-spec.md`, `docs/resume/resume-layout-baseline.json`, `app/styles/03-fonts.css`, `app/styles/13-resume-latex.css`, `public/fonts/cmu/`, `public/resume/`, `scripts/generate-resume-pdfs.mjs`, and `scripts/lib/resume-pdf-variants.mjs`. Require local Computer Modern fonts, existing bold emphasis and spacing, one-page US Letter output, and the existing build/calibration/layout/PDF gates plus visual inspection. The canonical variant gates may not cover a new job PDF: specify how that exact artifact gets checked without weakening the baseline or overwriting unrelated variants.

## Implementation-ready output

Return a standalone Markdown setup plan containing:

1. **Decision summary and comparison.** Source-backed report reconciliation; use/extend/reject decisions with licenses, costs, and unresolved evidence.
2. **Current versus required capability map.** Concrete files/symbols, existing commands, and gaps, with inspection status. Ask for only consequential missing choices; record safe provisional assumptions.
3. **Workflow graph.** Show both research lanes → synthesis → ingestion → dedupe/eligibility → initial Discord alert → fit score (with résumé/project evidence input) → every-eligible-job Codex tailoring → PDF validation/attachment → review/outcomes → discovery. Show needs-review and failed-validation holds without allowing either to disappear from durable state.
4. **Data and handoff contracts.** Minimal job record, identity/version rules, eligibility states, scoring rubric, per-job Codex payload, durable stage/delivery records, and recovery behavior. Include a representative technical job and a support job using clearly synthetic data.
5. **Atomic implementation sequence.** For each step: target files, prerequisite, minimal change, defining test/reproducer, verification command and expected result, configuration/secret requirements, and rollback. Confirm commands from current scripts/help; label unavailable commands as proposed. Preserve existing sessions and unrelated work. Keep credentials in the existing local secret mechanism, never in prompts, reports, logs, or Discord.
6. **Validation and operating runbook.** Fixture replay before live connections; independent checks for email, discovery freshness, eligibility, initial alert ordering, scoring, exact PDF coverage/visual quality, thread attachment, duplicate handling, crash recovery, and manual application status. Include expired browser sessions, MFA/access challenges, ambiguous delivery, and invalid PDFs. Distinguish prepared tests from executed results.
7. **Open decisions and risks.** Name real blockers, safe fallbacks, ongoing cost/review volume for every eligible job, and evidence required for acceptance. Finish with a scoped paste-ready implementation-agent prompt referring to this plan; do not claim implementation is complete.
