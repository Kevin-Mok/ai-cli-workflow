# Firstmate and Charlie: job-search handoff

## Working agreement

Firstmate coordinates the work. Charlie sets priorities and independently verifies results. At a milestone or before handing off, record decisions, brief rationale, evidence, open questions, and the next concrete step here. Use full absolute paths in user-facing commands. Keep the operational handoff local; send only short intentional status updates to Discord. Do not save private reasoning traces, credentials, or original emails in this file.

## Current decisions and proof

- Keep the existing Zoho mailbox and custom domain. The US OAuth account check succeeded on 2026-12-10 without reading messages. The setup guide and reusable script live in the job-search checkout under /home/kevin/coding/firstmate/data/2026-11-12-job-e2e/job-search-discord-mvp/ at docs/zoho-mail-setup.md and scripts/setup-zoho-mail-oauth.py.
- Kevin approved a one-time test of up to 20 LinkedIn and Indeed job alerts received in the preceding 30 days, starting with one original message. No mailbox changes, tracking-link visits, applications, or new scheduled ingestion. The earlier Outlook forwards were a separate pilot.
- Task continuity and Discord privacy landed in Firstmate PRs #4 and #5. The new bridge was installed and verified on 2026-12-10. Discord gets deliberate summaries, decisions and blockers only; raw inputs stay local.
- Target junior software roles, preferably 0–2 years, Toronto or remote Canada. Treat internships as internships. Verify exact employer posting and eligibility before matching approved resume evidence. Applications remain manual.

## Next

Record the result from the approved Zoho sample. Decide whether parser improvements are needed before opening additional messages or using historical leads for résumé matching.

## Zoho pilot result | 2026-12-10

- Succeeded with the first original LinkedIn email (8 distinct posting IDs). Checked 17 originals in total: 10 LinkedIn and 7 Indeed. The existing parser recovered 45 unique LinkedIn posting IDs, with 45 populated titles, company fields and location fields. It recovered no Indeed IDs from this sample; three LinkedIn alerts also produced no ID.
- The search was capped at 10 results per provider and then filtered by sender, job-alert subject, and exact receipt time. This is a sample, not a count of the whole mailbox or proof of complete coverage. The IDs and fields are unverified leads, not ranked matches. No employer availability/eligibility or resume fit was checked.
- Used Zoho’s read-only search and original MIME endpoints. No tracking URLs were opened, no mailbox writes or applications were made, and no raw originals were retained. The local pilot and counts are under /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/zoho-historical-pilot/.
- Next: reproduce why the Indeed sample yielded no usable IDs without following tracking redirects, then verify the best eligible junior leads against employer pages. No recurring inbox access is enabled by this pilot.

## Three-lead Zoho to résumé pilot | 2026-12-10

- Intuit DataX and Citi Operations Workbench matched by exact title, employer and location. Found the employer's direct application link for both; never opened either application form. Drafted and checked two one-page PDFs. McKesson held: same-title requisitions cannot be resolved from captured fields, and the résumé evidence does not establish the low-code-platform requirement.
- Proof, qualification notes, links and résumés: /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/zoho-linkedin-resume-pilot/check.md.
- For production, preserve a separate official apply URL and an identity confidence state. Never guess across same-title requisitions.

## Local résumé archive

- Save final tailored PDFs under /home/kevin/coding/job-search-discord-mvp/.local/resumes/ by broad role family, then company. Use a short role label and requisition in each filename. Preserve the index and keep the folder out of Git.

- Every future résumé must use the archive and verified-job finalizer documented at /home/kevin/coding/job-search-discord-mvp/.local/resumes/WORKFLOW.md. Run it after human-readable fit and posting evidence is verified. #job-postings is for verified jobs, official links, their reviewed one-page résumés, and a short evidence-based fit summary. No mailbox content, eligibility details, or raw evidence.

/home/kevin/coding/job-search-discord-mvp is the canonical job-search checkout. Use it for new work and artifacts. Preserve existing runs and worktrees under /home/kevin/coding/firstmate/data/2026-11-12-job-e2e/job-search-discord-mvp; that is a legacy checkout.

- Every #job-postings message must include the reviewed PDF plus its 200-DPI inline PNG for quick review and the short Why it fits summary. Render from the exact PDF in the same finalization step.

- MS = /home/kevin/coding/portfolio-site. Every new résumé must use the MS whitespace check in the canonical workflow. Fill one page with distinct, ranked evidence; no invented bullets or smaller type.

- Cite the full absolute path of every résumé PDF in #job-postings and in Kevin’s updates.

## Chat and Discord delivery

For active Firstmate work, mirror consequential decisions, verified results, any blocker needing Kevin, and confirmed push/PR milestones immediately to private #firstmate through Jarvis. Use sender-first email-style subjects that lead with the news, e.g. Charlie · Firstmate PR #6 is open. No generic Git or Update headings. Keep the body Caveman Lite, one or two lines. Roll up routine progress roughly every 30 minutes while active; do not repeat unchanged status. Keep full steering, raw transcripts, mailbox data and private handoffs backstage. Verified job cards remain in #job-postings. Verify the Discord receipt; if posting is blocked, tell Kevin in ChatGPT and do not reroute sensitive content.

Charlie should use /home/kevin/coding/firstmate/data/mirror-charlie-status.py for curated milestone mirrors and verify the returned message URL.

Kevin’s standing harness preference: never select, use, launch, dispatch, resume, or recommend Pi or Pi Signed for his work, including as a fallback. Do not mention either in user-facing chat, Discord, or summaries. Keep running the user-approved harness and do not replace it automatically.

## Standing Codex workflow

Until Kevin explicitly changes this, use Codex as the default harness for all Firstmate-coordinated coding work, including workers and subagents. If Codex is unavailable, report what is blocked rather than silently switching harnesses.

Kevin sets the vision, scope, and limits. Charlie oversees Firstmate: sets priorities, relays direction, independently verifies results, and reports back. Firstmate is the lead coordinator and owns dispatch and supervision of Codex workers and their subagents. Charlie does not bypass Firstmate to dispatch coding workers. This standing workflow does not authorize a new run or restart.


Before any Night run, save the proposed plan and Firstmate review, final approved plan, and morning handoff in the private Firstmate run directory. Give Kevin the full plan path. Keep it out of Git.

Dec 10–11 Night proposal: /home/kevin/coding/firstmate/data/2026-12-10-budgeted-night/proposed-plan.md. Private Firstmate review is in the same run directory. Launch requires current inventory and cutoff proof.
