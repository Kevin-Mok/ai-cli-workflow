# Review brief for overnight job-search automation

The owner needs a private queue of job postings, a verified tailored résumé for each eligible match, and a specific reason for each hold. **The owner cannot smoke-test or intervene overnight.** The run ends **Thursday, December 10, 2026 at 10:00 a.m. Toronto time (15:00 UTC)**. Use the current status below for a live review. The attached packet and original questions document the pre-launch proposal that Gemini reviewed.

## Final result at 09:45 Toronto, December 10

[Open the private morning handoff](../../data/2026-12-09-job-review-queue/morning/handoff.md) for the inbox, verification commands and decisions. All 17 job-search PRs landed. The 08:30 observation returned 100 first-page listings and zero retained. Later pages remain unverified. The eight saved postings include five needing evidence and three ineligible. None are ready. The latest weekly allowance was 49% at handoff.

The [Discord sender-label checkpoint](../../data/2026-12-09-discord-sender-labels/successor-checkpoint.json) remains local. Replaying one verified native message under a different item ID can repeat Kevin's identity, and a quoted credential can be partially exposed. The original bridge remains active. A future repair should accept explicitly public summaries and suppress unverified native free-form text. [Guarded deployment and rollback](../../data/2026-12-09-discord-sender-labels/deployment-plan.md).

## Current review context

As of December 9 at 21:25 Toronto, the local browser screen pairs each quoted requirement with its approved evidence and opens the verified PDF. A synthetic posting exercised two separate evidence groups, the PDF viewer, keyboard navigation and expiry. Seven of the eight stored employer descriptions could be verified and displayed. The remaining description lacks its original digest. The actual queue has five roles needing evidence, three ineligible and zero ready PDFs. The one fresh search returned 100 listings on the first Lever page and retained zero for its engineer/Toronto filter. Coverage beyond that page is unknown.

The next feature identifies which saved search actually retained a posting. Charlie independently reviews the private PRs in dependency order. The later primary-source observation is scheduled for 08:30 Toronto, subject to the persisted source controls at that time. The morning handoff starts at 09:45. Refresh the private records before quoting these counts. [Live implementation and proof](../../data/2026-12-09-job-review-queue/progress.md) · [Current delivery queue](../../data/2026-12-09-job-review-queue/pr-queue.md) · [Dot operating handoff](overnight-job-automation-dot.md)

## Files to attach for review

For Gemini, attach the [plain-text review packet](../../data/review-attachments/overnight-job-automation-review.txt). It contains this brief and the full text of all eight supporting files, labeled by path. Only one upload is needed. The [review ZIP](../../prompts/overnight-job-automation-review.zip) carries the same nine files separately for reviewers that accept archives.

| File in the ZIP | Why the reviewer needs it |
| --- | --- |
| `overnight-job-automation-review.md` | Read first. Defines the deadline, the owner's unavailability, and the requested verdict. |
| `openclaw/docs/employer-sources.md` | Documents source permissions, request limits, known gaps, and prior live versus fixture evidence. |
| `openclaw/src/core/employer-source.ts` | Shows how employer postings are fetched and what can count as a fresh observation. |
| `openclaw/src/db/employer-store.ts` | Shows which controls and responses survive a restart. Use it to challenge the replay plan. |
| `openclaw/src/core/job-resume.ts` | Defines résumé preparation, claim verification, and rendering checks. |
| `delivery/README.md` | Identifies current entry points, prerequisites, and manual steps. |
| `delivery/src/render.mjs` | Shows the fit-review inputs, exclusive file writes, and the point where an interruption can leave a partial packet. |
| `delivery/src/deliver.mjs` | Shows which PDF, posting, and receipt checks currently run in the Discord path. Assess which can run locally. |
| `delivery/test/delivery.test.mjs` | Shows exactly what the five simulated-delivery cases prove and which offline checks are still missing. |

The source files come from OpenClaw `2319e10` and the private delivery project `ecde399`. The queue and recurring runner are proposals. The December 2 results below summarize historical observations. Keep the original résumé, candidate and approval records, database, Discord receipts, and credentials in the private workspace.

**Message to paste with the upload:** “Read the handoff first and answer its four reviewer questions. Ground each improvement in a supplied file. Assume I cannot run a smoke test before launch or intervene overnight. Identify the worker-run check that would justify starting each stage.”

## What already works

| Component | Observed evidence | Gap for tonight |
| --- | --- | --- |
| Employer discovery | OpenClaw has a CLI for named Lever and Ashby boards. Earlier live runs captured full employer descriptions. SQLite preserves posting identity, versions, source controls, and retry history. The relevant local checkpoint is `fm/resume-whitespace-quo-20261117` at `2319e10`. | The CLI searches one known board at a time. A cache hit proves replay works. Proving recurring discovery requires a later observation from the employer. An observation timestamp alone cannot establish when a job was posted. |
| Matching and tailoring | The private delivery project at `ecde399` can render a one-page Letter PDF from a saved Lever posting, a fit review, and approved claims tied to source hashes. | Someone currently prepares the fit review. The renderer creates output files exclusively. An interruption after writing the PDF can leave an incomplete packet that a blind retry cannot finish. |
| Discord delivery | On December 2, one real CSC Generation role and its tailored résumé reached the approved channel. The downloaded PDF opened, its hash matched, and a live retry returned the same message. Five offline sender tests passed again during overnight planning. | The owner approved one send for that role. Recurring channel permission and a reusable eligibility and claims baseline remain open. The sender tests use simulated Discord and a synthetic PDF. |

The local sources describe the [employer capture results](../../data/2026-11-12-job-e2e/executor-report.md), [renderer inputs and sender behavior](../../data/2026-11-12-job-e2e/job-search-discord-mvp/README.md), and [December 2 delivery checks](../../data/2026-11-12-job-e2e/2026-12-02-csc-generation/checks.md). These links require the private workspace. This brief can be reviewed independently.

## Proposed order of work

1. **Prove one local packet before connecting discovery.** Work in the private delivery project. Use the existing OpenClaw capture and rendering code as a read-only dependency. Run a synthetic posting with Discord credentials absent. Verify the file hash, employer, title, page count, and layout on the exact PDF. Have the worker inspect the rendered page for clipping. Record whether that inspection actually occurred.
2. **Capture one real board.** Begin with CSC Generation on Lever because the renderer already consumes Lever postings. Use the existing request budget, cooldown, and private database. Save the canonical ID, employer URL, description version, and observation time. A successful fetch yielding zero matches is a valid result. If access fails, record the failure and continue offline work.
3. **Produce the morning queue.** Classify each posting as ready for review, needs evidence, or ineligible. Show the decisive requirement, its source, and the supporting claim or gap. Missing evidence stays unresolved. Reuse candidate facts only within their recorded approval. A fit score may order eligible roles. Every eligible role remains in the tailoring queue. Each result should open the job and its matching PDF or explain what blocked it.
4. **Prove reuse and recovery.** Run a second process against the same database. An unchanged posting should retain one queue entry and packet. A changed description should reopen review. Interrupt a synthetic render between the PDF and manifest writes, then verify recovery preserves the last complete packet. Schedule a later live observation within the board's controls. Record cached and newly fetched results separately.
5. **Expand after the first board passes.** Try a second supported board only if the first four stages have evidence. At 9:45 a.m. Toronto time, start the handoff. Record boards checked, fresh observations, duplicates suppressed, ready PDFs, held jobs, and the reason for each hold. If no eligible role appears, report the real count and label fixture-only proof explicitly.

## Unattended operating constraints

- Before launch, have the worker check its required read access, renderer, Poppler executables, private writable output, and time remaining. Verify one live worker, a fresh watcher heartbeat, and a sleep inhibitor bounded to the deadline. Earlier planning found a stale watcher. A bounded checkpoint covers only its own interval.
- Use one worker on `night/2026-12-09-job-review-queue` in the private delivery repository. Save small working checkpoints and push only to that verified private branch after the privacy check. Keep raw postings, applicant data, PDFs, receipts, and `NIGHT_NOTE.md` outside Git.
- Keep delivery local. Preserve existing LinkedIn and Greenhouse holds. Login, MFA, owner approval, paid APIs, application submission, external messages, deployment, and automatic worker restarts are outside the overnight run.
- Record human-only dependencies immediately in the private morning checklist. Retry a transient failure once with backoff. Stop the same check after three failures, time-box each workaround to 30 minutes, and continue independent work. If every remaining action needs the owner, save the evidence and stop early.

## Requested reviewer response

1. Give a **launch verdict**. Identify the weakest assumption and the smallest worker-run check that could change your verdict before live discovery.
2. Rank **up to three improvements**. For each, give the concrete failure it prevents, the smallest implementation change, and an observable pass condition. Address how the queue remains useful if none of the prior approvals cover a new posting.
3. Return a **revised overnight sequence** with a fallback for an inaccessible board, an incomplete PDF, or zero eligible matches. Name the first stage to cut if time runs short. Keep all owner actions for morning.
4. Specify **what the morning report may claim** from a live capture, a cache replay, a rendered PDF, and a synthetic test. Call out any remaining claim that would still require a human smoke test.
