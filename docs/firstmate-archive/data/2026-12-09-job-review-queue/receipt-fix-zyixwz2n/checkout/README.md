# Job-search Discord MVP

Deliver a verified job match as one Discord message with the employer link and a tailored résumé PDF. The sender downloads the actual attachment, checks its hash and opens it with Poppler. The local receipt makes a retry read back the same message.

A job review is only useful when the résumé and job source can be opened together. This helps applicants review the job and résumé together and records what Discord actually received.

The [offline forwarded-alert pilot](docs/forwarded-intake.md) compares synthetic LinkedIn and Indeed digests with local employer captures for manual review.

## Tech Stack

- Node.js performs one multipart Discord upload using built-in Fetch, FormData, and crypto.
- Poppler checks page count and extracts the employer and title from the downloaded PDF.
- The existing job-search-ops renderer preserves the approved portfolio claims and layout.

## Install and bootstrap

- Node.js 22+, Poppler (`pdfinfo` and `pdftotext`), and a Discord bot with view, send, attachment, and history permissions in the approved text channel.
- The compiled job-search-ops résumé module and a read-only portfolio checkout for rendering. The sender also accepts a previously verified PDF with a matching manifest.
- An absolute private run directory outside this checkout. Keep applicant data, tokens, PDFs, and delivery receipts there or in your local secret store.

## Day-to-Day Usage

1. Place `source.json` (the employer's public Lever API response, wrapped as `{source, observedUtc, posting}`), `candidate.json`, `approval.json`, and `evidence.json` from the checkpoint in the run directory. Approval entries use `id`, `claimSha256`, and `sourceSha256`; the approval also binds `sourcePath` and `sourceHash`.
2. Create `fit-review.json` with the SHA-256 of the serialized `posting` as `postingVersion`, the employer as `company`, and the approved Discord channel ID as `approvedChannel`. Record `technicalMatch`, `workAuthorization` (`authorizedInCanada`, `sponsorshipNeeded`, `torontoInterview`), and `fit` (a list of requirements with approved claim IDs in each `evidence` array). The eligibility fields reflect the verified Toronto workflow.
3. Set `JOB_RESUME_MODULE` to the absolute path of the compiled `core/job-resume.js` and `PORTFOLIO_ROOT` to the read-only portfolio path. Run `node src/render.mjs /path/to/private-run`. Inspect the generated preview before setting `visualInspection` to `passed` in the generated manifest.
4. Set `DISCORD_CHANNEL_ID`, `DISCORD_GUILD_ID`, `DISCORD_BOT_ID`, and `DISCORD_BOT_TOKEN` in your local environment. Run `node src/deliver.mjs --send /path/to/private-run`. The first send rechecks the employer's live posting and pins the bot, guild, channel, and PDF.
5. Use `node src/deliver.mjs --verify /path/to/private-run` for read-only Discord verification. Retain `discord-send-intent.json` and `discord-receipt.json`. If a response was lost and the message cannot be located, inspect the existing Discord channel history before resuming. The sender holds the pending intent while the send outcome is uncertain.

## CLI reference

- Verify the local PDF before visual review with `node src/deliver.mjs --verify-local /path/to/private-run`. It checks the manifest's Lever URL pair, PDF hash, page count, employer and title. It reports the existing visual-inspection status and works without Discord credentials or network access.
- Render locally with `node src/render.mjs /path/to/private-run`. Open the filename in the printed result or manifest. The PDF is content-addressed. The manifest changes only after the PDF passes local verification. Rerunning the same approved inputs reuses the verified packet. A changed packet needs a separate run directory once Discord delivery has started.
- Deliver once with `node src/deliver.mjs --send /path/to/private-run`.
- Read the existing Discord message with `node src/deliver.mjs --verify /path/to/private-run`.

## Verify locally

Run `node --test`. The tests simulate Discord and use a synthetic PDF. They cover the single message, non-match, retry, lost response, changed posting, and attachment tampering. The command makes no network requests.

## Local employer review queue

Build the queue from the operator's existing OpenClaw SQLite ledger. The command opens the original read-only, works on a private snapshot, and atomically publishes `queue.json`. Store the output outside this repository in an owner-only directory. Node 22.13+ provides the built-in SQLite API.

`node src/review-queue.mjs --db /private/jobs.sqlite --openclaw-dist /path/to/openclaw/dist/src --out /private/morning`

Add `--receipt /private/capture.json` for each collector run to report. The receipt contains the collector's run ID, observed UTC time, exit code and JSON result. The queue reconciles it with the stored request ledger. Each observation reports its ledger request time, HTTP requests, raw listing count if available and verified retained IDs. Lever board filters without a posting-age limit can reconcile ID membership against the recorded response and exact ingestion time. Other capture shapes label membership unverified. Cache-only runs report the stored response time and zero fresh requests. Stored jobs retain their own capture and publication dates. The receipt’s stop reason must agree with the stored run or its recorded not-found response. When an older run has no historical evidence for a reported stop, rebuilding leaves the last queue in place.

Add `--reviews /private/reviews` to prepare local Lever PDFs. Each subdirectory must use its canonical lead ID and contain the four existing approval inputs from the rendering instructions above: candidate, evidence, approval and fit review. Supply the same renderer and portfolio environment used for local rendering. Readiness requires a fresh complete description, a current eligibility decision, a matching raw employer response, verbatim requirements and approved claims. Fit priority does not exclude eligible roles. Each result includes the local PDF path and SHA-256 or the reasons holding that role. An unchanged replay reuses its packet. A changed posting requires a current decision and review. The previous artifact remains available. See [queue smoke checks](docs/smoke-tests.md).

Read the saved inbox with `node src/review-queue.mjs --show /private/morning/queue.json`. The reader shows source observations and saved roles separately, puts ready roles first, and lists a next action and up to two source excerpts for each hold. It calculates freshness at viewing time. Once a ready role's description exceeds 24 hours, the reader withholds the PDF until a refresh and rebuild. Add `--plain` for a plain-text report.
