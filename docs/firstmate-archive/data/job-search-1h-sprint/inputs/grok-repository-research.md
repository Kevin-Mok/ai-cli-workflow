# Grok repository research

**Observed:** 2026-11-06, America/Toronto (EST, UTC-5). X post dates are converted from UTC to Toronto dates.

**Status:** research only. No candidate was installed, cloned, or run; no account was connected, Discord message sent, or application submitted. Research used source-reading tools and local scripts to inspect the attachment and prepare this report. No candidate capability is `executed`.

**Verification labels**
- `source-confirmed`: I read the cited function or line range at a pinned commit.
- `documented-only`: docs or README only. Claims from the attached README carry the label `documented-only (attached README)`.
- `reported-by-user`: an X post only.
- `unverified`: not enough evidence.

---

## 1. Scope, date, attachments read, and limitations

### Attachments read

At 16:24 EST the user supplied ZIP `01M6SBYQC27J23N12JTF88E9ZY.zip` (SHA-256 `7c42a004…b2084f`). I listed it with Python `zipfile`, checked for path traversal and symlinks (none found), and extracted only the text files to `/workspace/job-research-attachments/`. The original ZIP was not modified. Its contents:

| Archive member | Contents | Hash check |
|---|---|---|
| `grok-research-upload.md` (37,660 bytes) | Embeds both READMEs as `<reference_document>` blocks plus the task prompt | SHA-256 `c5117ad9…b71f1` matches `manifest.json` |
| Embedded `firstmate-readme` (orig. `/home/kevin/coding/firstmate/README.md`) | 21,481 bytes | I recomputed SHA-256 `c005f95d…57f33`; it **matches** the manifest |
| Embedded `openclaw-readme` (orig. `/home/kevin/coding/openclaw/README.md`, title "OpenClaw Job Ops POC") | 9,513 bytes | I recomputed SHA-256 `8953b306…2c982c4`; it **matches** the manifest |
| `START-HERE.txt`, `manifest.json` (created 2026-11-06 21:03 UTC = 16:03 EST) | Packaging notes | Treated as data; I followed none of their instructions |

**Both READMEs are now supplied.** The earlier "both missing" limitation is withdrawn.

**Still missing:** neither README has a version number or date. I could not see the files the POC README links to: `docs/openclaw-*.md`, `config/*.example.json*`, `src/`, `tests/`. So the POC's code, its OpenClaw version, its Discord payload shape, and whether its tests pass are all **unverified**. Every POC statement below is `documented-only (attached README)`. None of it is proven to work live.

### Tools available and actually used
- **Built-in public X search** (`x.search_posts_all`): 15 calls, read-only. I did not use the user's X account.
- **Repository reads.** In the first draft I used read-only `curl` against the GitHub REST API and raw.githubusercontent.com for metadata, licenses, trees, and READMEs. In this revision I read source files, issues, and PRs through the built-in `cursor-github` read tools (`get_file_contents`, `get_issue`, `list_issue_comments`, `get_pull_request`, `search_issues`, `list_commits`). I connected no accounts.
- **WebFetch** for official Playwright and LinkedIn docs.
- Available tools covered public X discovery, GitHub file/history/issue reads, public documentation retrieval, and local attachment processing. No access to the user's local checkout, running Firstmate/OpenClaw instances, mailbox contents, LinkedIn session, or Discord server was used or established.

### Coverage by capability

| Capability | Coverage |
|---|---|
| Email ingestion | Upstream OpenClaw IMAP sender gate and state are `source-confirmed`. The POC has the Gmail Pub/Sub path scaffolded and alert fixtures (attached README). |
| Non-X job discovery | The POC has browser-backed Indeed sync (attached README). JobSpy site selection, model, and the Indeed scraper are `source-confirmed`. |
| Normalize / dedupe / eligibility | Per the attached README, the POC already has normalization, dedupe, and a Toronto `M1E 4V4` location policy. Role-family eligibility for technical and support roles is not described there beyond lane names such as `it-support-aws`; the alert ID `call-centre-canada-remote` suggests support roles are in scope. |
| Discord alert, same thread, attachment | Upstream OpenClaw thread creation and file upload are `source-confirmed`. The POC has a "review-thread plan/projection"; its Discord bot connectivity is **scaffolded, not live-tested** (attached README). |
| 1–10 fit score | Not described in the attached README. Not verified in any assessed slice. |
| Tailored résumé, PDF, validation | The POC picks a "resume lane" and drafts packets "without inventing experience" (attached README). RenderCV's PDF compile is `source-confirmed`. PDF validation was not found in the assessed slices. |
| Durable review / manual-application outcomes | The POC has `approve`/`reject`/`note`/`resume`/`apply-status … applied_manually`, with SQLite as canonical state (attached README). |
| LinkedIn session | Docs only (§4). |

---

## 2. Repository assessment table

Pinned commits:
- OpenClaw [`38f68a10828d`](https://github.com/openclaw/openclaw/tree/38f68a10828d) (2026-11-06)
- JobSpy [`68b88d6909a2`](https://github.com/speedyapply/JobSpy/tree/68b88d6909a2) (2026-10-27)
- RenderCV [`1d4b87bc427e`](https://github.com/rendercv/rendercv/tree/1d4b87bc427e) (2026-03-25)
- Playwright [`dc668b5a44c1`](https://github.com/microsoft/playwright/tree/dc668b5a44c1) (2026-11-06)
- JobOps [`7fac74fc709a`](https://github.com/DaKheera47/job-ops/tree/7fac74fc709a) (2026-10-27)

Line ranges are from the files fetched at those commits.

| capability | canonical repository URL | X discovery URL | license evidence URL | maintenance evidence/dates | relevant feature evidence URLs | verification level | local integration seam | costs/authentication | gaps/risks | recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| Upstream runtime: IMAP trigger, Discord thread creation and file upload | [openclaw/openclaw](https://github.com/openclaw/openclaw) (OpenClaw Foundation; not a fork or archive). **Upstream ≠ the user's POC.** | Release-note repost (third party, not the maintainer): [@MichaelGannotti, 2026-11-05](https://x.com/MichaelGannotti/status/2118393153824632893) | [LICENSE @38f68a1 (MIT)](https://github.com/openclaw/openclaw/blob/38f68a10828d/LICENSE) | Release [v2026.11.1](https://github.com/openclaw/openclaw/releases/tag/v2026.11.1) (2026-11-05). Issue [#193126](https://github.com/openclaw/openclaw/issues/193126) (open; see §3) | IMAP gate: [`evaluateImapSender` L145–L215](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/src/sender-gate.ts#L145-L215), [`mapImapAuthStrength` L108–L143](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/src/sender-gate.ts#L108-L143). IMAP state: [`createImapState`/`initializeImapCursor` L18–L76](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/src/state.ts#L18-L76). Threads: [`createThreadDiscord` L255–L376](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/discord/src/send.messages.ts#L255-L376). Upload: [`sendDiscordChunks`/`sendDiscordMedia` ≈L277–L378](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/discord/src/send.shared.ts#L277-L378). Docs: [imap.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/imap.md), [gmail.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/cron-jobs/gmail.md) | IMAP gate, cursor, and claims: **source-confirmed**. Thread creation with delivery result: **source-confirmed**. First-message file upload: **source-confirmed**. Watcher retry and skip after 3 attempts: **documented-only** | The POC README says it is "built on top of OpenClaw" with Discord routing and Gmail Pub/Sub **scaffolded** (attached README). Seam: the POC's existing Discord review-thread projection calls upstream thread creation once per lead, stores the returned thread ID in SQLite, then sends the validated PDF as media to `channel:<threadId>`. Version compatibility is **unknown**. | Self-hosted, MIT. Needs a Discord bot token, IMAP credentials or Gmail plus a GCP Pub/Sub project, and a model provider (paid or local). | IMAP is not exactly-once ([imap.md "Watcher runtime"](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/imap.md)). When an upload is too large, `sendDiscordMedia` **falls back to text** instead of failing. Very high issue churn. | **Shortlist #1.** Extend the POC's existing OpenClaw usage. |
| Résumé PDF render | [rendercv/rendercv](https://github.com/rendercv/rendercv) (maintainer `sinaatalay`; also runs the hosted app.rendercv.com) | Repo-discovery aggregator: [@tom_doerr, 2026-07-05](https://x.com/tom_doerr/status/2073739036284408193). Usage report: [@sirabzi, 2026-07-28](https://x.com/sirabzi/status/2082239737364926716) | [LICENSE @1d4b87b (MIT)](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/LICENSE); [pyproject L36](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/pyproject.toml#L36) | Release [v2.8](https://github.com/rendercv/rendercv/releases/tag/v2.8) (2026-03-21). Default-branch commit 2026-03-25. Open dev PRs to 2026-11-03. Issue [#753](https://github.com/rendercv/rendercv/issues/753) (hosted app; see §3) | [`generate_pdf` L17–L45](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/src/rendercv/renderer/pdf_png.py#L17-L45) compiles Typst with typst-py; [`generate_png` L48–L92](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/src/rendercv/renderer/pdf_png.py#L48-L92). Dependencies: [pyproject L51–L64](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/pyproject.toml#L51-L64) (`typst` is only in the `full` extra) | PDF compile: **source-confirmed**. YAML schema validation: **documented-only** (pydantic dependency) | The POC "chooses a resume lane" and drafts packets (attached README). Seam: an adapter turns the chosen lane's locked facts plus job-specific ordering into RenderCV YAML, renders the PDF and a page PNG, then hands both to the validator. | Free local library. No auth. The hosted app is separate and optional. | `generate_pdf` writes the file and returns its path; it does not check the output. Release is seven months old. | **Shortlist #2.** |
| Non-X discovery (Glassdoor, ZipRecruiter, Google, and others beyond Indeed) | [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy) | Aggregator: [@tom_doerr, 2026-05-21](https://x.com/tom_doerr/status/2057359242735112315). Usage by another maintainer: [@ShaheerSarfaraz, 2026-03-15](https://x.com/ShaheerSarfaraz/status/2033296098576539681) | [LICENSE @68b88d6 (MIT)](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/LICENSE) | Release [v1.4.1](https://github.com/speedyapply/JobSpy/releases/tag/v1.4.1) (2026-10-23). Issue [#441](https://github.com/speedyapply/JobSpy/issues/441) (open; no maintainer reply) | Site map [L37–L47](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/__init__.py#L37-L47); `scrape_jobs` [L61–L147](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/__init__.py#L61-L147); `JobPost` [L155–L191](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/model.py#L155-L191); default sites [L244–L246](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/model.py#L244-L246); Indeed `seen` dedupe [L59–L83](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/indeed/__init__.py#L59-L83) | Site selection, model, per-site errors: **source-confirmed**. Cross-site dedupe: **absent in `scrape_jobs`** (source-confirmed) | The POC already has its own Indeed sync, normalization, and dedupe (attached README). Seam: an optional sidecar that writes `JobPost` JSONL into the POC's existing normalizer. | Free. No auth. Its README suggests proxies; not adopted here. | **LinkedIn is in the default site list**, so callers must pass `site_name` explicitly. Indeed is reached at `apis.indeed.com/graphql` ([L40](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/indeed/__init__.py#L40)); I did not research that site's terms. | **Deferred / optional.** Use only if the POC's sources prove insufficient. |
| Persistent browser context (manual handoff) | [microsoft/playwright](https://github.com/microsoft/playwright) | Changelog repost: [@azu_re, 2025-07-11](https://x.com/azu_re/status/1943661250547945961) | [LICENSE @dc668b5 (Apache-2.0)](https://github.com/microsoft/playwright/blob/dc668b5a44c1/LICENSE) | Release [v1.65.0](https://github.com/microsoft/playwright/releases/tag/v1.65.0) (2026-11-05). No issue reviewed | [`launchPersistentContext` docs](https://playwright.dev/docs/api/class-browsertype#browser-type-launch-persistent-context) | Mechanism: **documented-only**. LinkedIn compatibility: **unverified** | The POC already uses persistent OpenClaw browser profiles for Indeed (attached README), so no new dependency is needed. | Free | Same constraints as §4. | **Deferred.** Not a new dependency. |
| End-to-end job tool (reference) | [DaKheera47/job-ops](https://github.com/DaKheera47/job-ops). Name collision with the user's "Job Ops POC". | Maintainer announcement from his own account linking the repo: [@ShaheerSarfaraz, 2026-02-16](https://x.com/ShaheerSarfaraz/status/2023515621779271864) | [LICENSE @7fac74f (AGPL-3.0 + Commons Clause, source-available)](https://github.com/DaKheera47/job-ops/blob/7fac74fc709a/LICENSE) | Release [v0.14.0](https://github.com/DaKheera47/job-ops/releases/tag/v0.14.0) (2026-10-27) | [README](https://github.com/DaKheera47/job-ops/blob/7fac74fc709a/README.md) | **documented-only** | None. It would duplicate the POC. | Self-hosted. LLM and Gmail OAuth. | Commons Clause restricts reuse. It duplicates the POC stack. An open proposal PR [#798](https://github.com/DaKheera47/job-ops/pull/798) adds optional CAPTCHA solving; that is a proposal, not a current default. | **Rejected** on license and stack duplication grounds. |

Discovery notes kept outside the table (not assessed):
- [imapflow](https://github.com/postalsys/imapflow) ([MIT LICENSE.txt](https://github.com/postalsys/imapflow/blob/baf7ad67410d/LICENSE.txt)) is pinned by upstream OpenClaw's [IMAP plugin package.json](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/package.json).
- [imap_tools](https://github.com/ikvk/imap_tools), [discord.py](https://github.com/Rapptz/discord.py), [discord.js](https://github.com/discordjs/discord.js), and [browser-use](https://github.com/browser-use/browser-use) were surfaced by X searches. I didn't inspect their features. Whether the POC needs them depends on its unseen code.
- Firstmate is public at [kunchenguid/firstmate](https://github.com/kunchenguid/firstmate). The attached README links the maintainer's X account @kunchenguid. Latest commit is [`bf05a4f`](https://github.com/kunchenguid/firstmate/commit/bf05a4fcd69b8bb27f261177eac4abb57f98aa1b) (2026-11-06). The README says MIT; I did not fetch the LICENSE file.

---

## 3. Shortlist, inspected behavior, issues, and rejected candidates

### Attached README findings: `documented-only (attached README)`, not proven live

**OpenClaw Job Ops POC**

Implemented locally, per its "Status" section:
- Replay of Indeed and LinkedIn alert fixtures
- Normalization and dedupe
- Toronto `M1E 4V4` location policy
- Résumé "lane" routing (e.g. `it-support-aws`, `aws-python`)
- Draft packets "without inventing experience"
- SQLite as canonical state; "Discord review projection" is rebuilt from the DB
- Operator actions including `apply-status … applied_manually`
- Browser-backed Indeed sync with a persistent OpenClaw profile, blocked-page detection, and audit records
- Browser-backed X news sync. This is **out of scope and must not be repurposed** for this loop.
- Tests

Scaffolded, not live-tested: Discord bot connectivity, Gmail Pub/Sub watch delivery, a live gateway run, and successful Indeed fetches beyond Cloudflare handling.

Deferred: auto-apply.

**Not described in the README:** an IMAP path, a 1–10 fit score, tailored PDF generation or validation, and Discord file attachment.

**Firstmate**
- It is an "agent distro". The first mate spawns crewmates, each in its own git worktree and visible session.
- Task shapes: *ship* (PR or local merge, under project modes `no-mistakes`, `direct-PR`, or `local-only`) and *scout* (a report at `data/<id>/report.md`).
- State lives on disk. The first mate is read-only over projects except for guarded operations.
- An optional **Relay** posts public replies on X and Discord. **Relay should stay off** for this loop: it is a public-mention reply interface, not the POC's controlled per-job Discord delivery adapter. No outbound posting is authorized in this research task.

### Shortlist

1. **Extend the POC on upstream OpenClaw.** What I read in the source:
   - **IMAP sender gate** (`source-confirmed`). It rejects any message without exactly one `From` (`invalid-from`). It then checks `allowedSenders`, which accepts exact addresses or `@domain`. Next it checks a sender-bound `+token` on the recipient address (constant-time compare). Without a token, mail older than `AUTH_FRESHNESS_MS` (48 hours) is rejected. It then runs `mailauth`, and `dmarc=pass` maps to `verified`.
   - **Trusted Authentication-Results header.** A header from a configured trusted server maps to `asserted`, but only when `acceptTrustedAuthservId` is set.
   - **Default floor.** Per [imap.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/imap.md), the default `min` is `verified`. Admitting `asserted` or `unverified` mail is an explicit opt-in.
   - **Recommendation:** keep the `verified` default. Test real alert samples first (see §5). Don't lower `senderAuth.min`; the docs' own advice is to fix sender DNS/signing before lowering it.
   - **IMAP state** (`source-confirmed`). A UIDVALIDITY plus `lastSeenUid` cursor, a 7-day-TTL `dispatch-claim` store, and attempt counters. A changed UIDVALIDITY starts a new baseline rather than replaying old mail.
   - **Discord thread creation** (`source-confirmed`). For forum or media channels the first chunk becomes the starter message, and the rest is sent as follow-ups. It returns `initialMessageDelivery.status:"delivered"` with message IDs. On a partial failure it throws `DiscordThreadInitialMessageError` with `failedChunkDelivery` set to `unknown` or `not_delivered`.
   - **Discord upload** (`source-confirmed`). Files ride only on the first chunk, sent as a multipart create with `nonce-protected-create` safety. If Discord rejects the file as too large, it sends a fallback text message instead. **The POC adapter must treat that fallback as an attachment failure.**
   - **Substantive issue:** [#193126](https://github.com/openclaw/openclaw/issues/193126), opened 2026-11-05. With `min:"asserted"` and a trusted authserv ID, valid RFC 8601 comments such as `mx.example.com (Postfix)` cause rejection. The project's review bot [confirmed the path against current source](https://github.com/openclaw/openclaw/issues/193126#issuecomment-6647539958) and flagged it for security review. The fix PR [#193127](https://github.com/openclaw/openclaw/pull/193127) was **open and unmerged** when I checked on 2026-11-06. This affects only the opt-in `asserted` path.
2. **RenderCV** (`source-confirmed`). `generate_pdf` compiles Typst to a PDF and returns the path. It runs no checks on the output.
   - **Substantive issue:** [#753](https://github.com/rendercv/rendercv/issues/753) is about the **hosted** app's data migration. The maintainer [replied on 2026-10-29](https://github.com/rendercv/rendercv/issues/753#issuecomment-6506462669) offering to rescue the data by email. It is **unresolved**. It doesn't affect the local library, but it's a reason not to rely on the hosted app.
3. **PDF validator.** I found no inspected open-source candidate (qpdf or similar was not researched). The checks are specified as acceptance tests in §5.

### Deferred
- **JobSpy.** The POC already covers Indeed sync, normalization, and dedupe. `scrape_jobs` only concatenates and sorts per-site rows; it does not dedupe across sites.
  - **Issue [#441](https://github.com/speedyapply/JobSpy/issues/441)** (2026-10-25, open) asks for a local page cache. A contributor [proposed an opt-in cache on 2026-10-29](https://github.com/speedyapply/JobSpy/issues/441#issuecomment-6495573179). No maintainer had replied when I checked.
- **Playwright.** The POC already has persistent profiles (attached README).

### Rejected
- **JobOps:** source-available license, and it duplicates the stack.
- **Unassessed libraries** (see the discovery notes in §2): not evaluated.

---

## 4. Authenticated LinkedIn findings

**Proven from primary docs (fetched 2026-11-06):**
- **Official API.** The only self-serve permissions are `profile`, `email`, and `w_member_social`. Talent programs need partner approval, including Apply Connect, RSC, and Apply with LinkedIn. No self-serve job-search API is listed. Source: [LinkedIn API access](https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access).
- **User Agreement** (effective 2025-11-03), [§8.2](https://www.linkedin.com/legal/user-agreement). It prohibits:
  - using another's account or "copying cookies" (item 1)
  - scraping software or browser plugins (item 2)
  - bypassing access controls or use limits (item 3)
  - "bots or other unauthorized automated methods" (item 13)
  
  This is the site's own risk position. Separately, this task's restrictions rule out cookie or storage-state export, evasion, proxies, stealth, and CAPTCHA solving.
- **Job-alert emails are an official LinkedIn feature.** Alerts can be delivered daily or weekly by email and/or app notification, with up to 20 alerts per member. Source: [LinkedIn Help: Job alerts](https://www.linkedin.com/help/linkedin/answer/a511279). The POC already replays LinkedIn alert fixtures (attached README). Whether real alert emails pass the IMAP `verified` gate is unknown until tested.
- **Playwright mechanism.** `launchPersistentContext(userDataDir)` keeps cookies and storage in a dedicated directory. A directory can't be shared by two instances. Automating Chrome's default profile is unsupported. Headless is the default. Source: [Playwright docs](https://playwright.dev/docs/api/class-browsertype#browser-type-launch-persistent-context).
- **Upstream OpenClaw login guidance.** It advises manual login in a dedicated headed profile, warning that automated logins "can lock the account". Source: [browser-login.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/tools/browser-login.md).

**Unknown:**
- How LinkedIn behaves in headless sessions.
- How long a session lasts and when it re-prompts for MFA.
- Any published numeric rate limit. JobSpy's README mentions 429 responses, but that is anecdotal, not a quota.
- Whether any automated read is acceptable under §8.2.

**A later user-authorized test** (a dedicated headed profile; the human logs in and completes MFA; read-only; one page) could establish whether the profile persists across restarts and when re-login is required. It **could not** establish permission, rate limits, or long-term account safety.

**Recommended path:**
1. LinkedIn alert emails, through the POC's alert-ingest path (Gmail Pub/Sub scaffold or upstream IMAP).
2. Manual browser handoff: the user opens the job and hands over the URL.

The browser option stays deferred, not proven.

---

## 5. Handoff to synthesis

### Minimal components

All are proposals; none is implemented by this research.

1. **Ingest.** Use the POC alert path. Keep `verified` sender auth. Wrap every email and job body in an untrusted-content envelope: the reader is a restricted agent without filesystem, runtime, web, or browser actions, like upstream's `mail_reader` with explicit `deny` groups ([imap.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/imap.md)).
2. **Normalize, dedupe, eligibility.** Reuse the POC's existing logic. Add configurable role families (software, DevOps/cloud, IT help desk, technical/customer support, call centre) next to the location policy. Store a reason for every rejection.
3. **Initial Discord thread.** The POC projection calls upstream thread creation. Persist `thread_id` plus the delivery IDs. On `unknown`, inspect the thread before any retry.
4. **Fit score (1–10).** After the initial alert, update that same thread with the score and explanation; each claim cites job-text spans and fact-base IDs. Store the rubric, model, prompt version, and evidence. Score is separate from eligibility: a low score must not silently suppress the required résumé for an eligible lead.
5. **Tailored résumé for every eligible job.** Select and reorder only from the locked fact base. A diff check rejects untraceable text. Render with RenderCV.
6. **Validate, then attach** to the same `thread_id`. The attach step is idempotent on `(lead_id, pdf_sha256)`.
7. **Record outcomes** with the POC's `apply-status`. Applications stay **manual only**.
8. **Firstmate:** for later authorized implementation, use report-only `scout` tasks or explicitly bounded `local-only` ship tasks, with an allowlisted checkout, input/output paths, time/work limits, acceptance tests, and no account, posting, or application authority. The attached README documents Codex support with bounded foreground checkpoints; choose local Codex to match the existing workflow. These are proposed task constraints, not proof that the current configuration enforces them. Relay stays off.
9. **Credentials:** Discord, mail, and `pass` credentials never enter model contexts.

### Proposed PDF acceptance tests
- The file parses as a PDF.
- Page count is within the lane's limit.
- Extracted text contains the name and contact details, and no template placeholders.
- Inspect rendered pages for clipping, overflow, unreadable text, and missing content; combine page-image review with extracted-text coverage. A PNG being within page bounds alone does not prove that no content was lost.
- Fonts are embedded.
- File size is under the Discord upload limit, so the text fallback never triggers.
- The resulting message ID lands in the stored thread.

### Unresolved questions
- The POC's OpenClaw version and the contents of its linked docs, config, and code.
- Whether the Indeed `pass` re-authentication complies with Indeed's terms (not researched).
- Which role families are eligible.

### Checks to run before implementation
1. Inspect the POC's `src/`, its config, and its OpenClaw version.
2. Run real LinkedIn and Indeed alert samples through the IMAP gate on a test mailbox, and record the `gate=` result.
3. In a private test server: create a thread, attach a PDF, then attach an oversized PDF and confirm the fallback is detected.
4. Replay the same lead twice and confirm one record, one thread, and one PDF.
5. Run the PDF acceptance tests above using each résumé lane; confirm every tailored claim traces to the approved fact base. Deliberately test corrupt, empty, oversized, and placeholder-containing files and record failures without marking delivery successful.
6. Use fixtures for each permitted technical/support role family, location and work-authorization restrictions, unknown eligibility, expired jobs, and cross-source duplicates. Unknown eligibility must be held for review rather than silently approved.
7. Exercise score endpoints 1 and 10, contradictory evidence, and a low-scoring but eligible lead; require cited evidence and a tailored résumé for every eligible case.
8. Restart and replay after each workflow boundary: intake, initial alert, score, PDF render, attachment, and manual outcome update. Expect stable lead/thread IDs and no duplicate side effects. Confirm `applied_manually` is recorded only from an operator action.
9. Confirm blocked or expired sessions stop without evasion, and that account secrets and untrusted posting instructions never reach an action-capable model context. Get a terms review before any LinkedIn browser use.

### X query log

Observed 2026-11-06 America/Toronto. 15 calls. "Useful" marks the queries that produced candidates.

| # | Query | Results |
|---|---|---|
| 1 | `JobSpy github.com scraper jobs -is:retweet` | 0 |
| 2 | `openclaw github job search -is:retweet` | 10, aggregators |
| 3 | `("browser-use" OR stagehand OR playwright) "persistent context" OR "user data dir" login session github -is:retweet` | 3 |
| 4 | `(RenderCV OR "resume as code" OR "JSON Resume") PDF github -is:retweet` | 1 |
| 5 | `(imapflow OR "imap-tools" OR imapclient) email github -is:retweet` | 1 |
| 6 | `(discord.py OR discord.js) thread file attachment bot github -is:retweet` | 0 |
| 7 | `url:"github.com/speedyapply/JobSpy"` | 7, useful |
| 8 | `url:"github.com/openclaw/openclaw"` | 10 |
| 9 | `url:"github.com/rendercv/rendercv"` | 9, useful |
| 10 | `url:"github.com/browser-use/browser-use"` | 10 |
| 11 | `url:"github.com/postalsys/imapflow" OR url:"github.com/ikvk/imap_tools"` | 6 |
| 12 | `url:"github.com/Rapptz/discord.py" OR url:"github.com/discordjs/discord.js"` | 8 |
| 13 | `from:ShaheerSarfaraz github` | 5, useful (maintainer) |
| 14 | `url:"github.com/microsoft/playwright" (persistent OR launchPersistentContext OR "user data")` | 6 |
| 15 | `"job alerts" (gmail OR email OR imap) discord bot github -is:retweet` | 0 |

On provenance: the @tom_doerr posts are repo-discovery aggregation, not usage reports.

### Dated source ledger

All retrieved 2026-11-06 America/Toronto.

| Source | Date | Caveat |
|---|---|---|
| Attached ZIP `01M6SBYQC27J23N12JTF88E9ZY.zip` (manifest 16:03 EST) | READMEs undated | Hashes match the manifest |
| [OpenClaw sender-gate.ts](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/src/sender-gate.ts), [state.ts](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/imap/src/state.ts), [send.messages.ts](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/discord/src/send.messages.ts), [send.shared.ts](https://github.com/openclaw/openclaw/blob/38f68a10828d/extensions/discord/src/send.shared.ts), [imap.md](https://github.com/openclaw/openclaw/blob/38f68a10828d/docs/automation/imap.md) | commit 2026-11-06 | |
| [OpenClaw #193126](https://github.com/openclaw/openclaw/issues/193126) / [PR #193127](https://github.com/openclaw/openclaw/pull/193127) | 2026-11-05 | Open |
| [JobSpy __init__.py](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/__init__.py), [model.py](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/model.py), [indeed/__init__.py](https://github.com/speedyapply/JobSpy/blob/68b88d6909a2/jobspy/indeed/__init__.py) | commit 2026-10-27 | |
| [JobSpy #441](https://github.com/speedyapply/JobSpy/issues/441) | 2026-10-25 | Open |
| [RenderCV pdf_png.py](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/src/rendercv/renderer/pdf_png.py), [pyproject.toml](https://github.com/rendercv/rendercv/blob/1d4b87bc427e/pyproject.toml) | commit 2026-03-25 | Older than today |
| [RenderCV #753](https://github.com/rendercv/rendercv/issues/753) | 2026-05-24, last maintainer reply 2026-10-29 | Open |
| [JobOps LICENSE](https://github.com/DaKheera47/job-ops/blob/7fac74fc709a/LICENSE) / [PR #798](https://github.com/DaKheera47/job-ops/pull/798) | 2026-10-27 / 2026-10-29 | |
| [Playwright LICENSE](https://github.com/microsoft/playwright/blob/dc668b5a44c1/LICENSE) and [docs](https://playwright.dev/docs/api/class-browsertype#browser-type-launch-persistent-context) | live | |
| [LinkedIn User Agreement](https://www.linkedin.com/legal/user-agreement) | effective 2025-11-03 | |
| [LinkedIn API access](https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access) | undated | |
| [LinkedIn job alerts help](https://www.linkedin.com/help/linkedin/answer/a511279) | undated | |
| [Firstmate commit bf05a4f](https://github.com/kunchenguid/firstmate/commit/bf05a4fcd69b8bb27f261177eac4abb57f98aa1b) | 2026-11-06 | |
