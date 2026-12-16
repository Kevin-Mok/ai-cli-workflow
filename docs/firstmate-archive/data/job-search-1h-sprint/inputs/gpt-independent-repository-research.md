# GPT independent repository research

## Date, scope, attachments read, and independence

**Research date:** 2026-11-06, America/Toronto. **Status:** public-source research complete; local implementation assessment blocked by missing attachments. Recommendations below are conditional additions or reuse decisions, not a verified migration plan.

**Independence statement:** I independently searched primary project sites, canonical repositories, vendor documentation, and official employer/job-board pages. I did not read, retrieve, or use Grok's report. X was not used for discovery or job leads and is excluded from the proposed lead pipeline.

The scope is a small extension to the existing Firstmate/OpenClaw POC for technical roles and IT/help desk, technical/customer support, and eligible call-centre work. The required sequence is: email plus fresh agent discovery; normalization, deduplication and eligibility; initial Discord alert; explained 1–10 fit score; Codex résumé for **every eligible job**; validated PDF in the same thread; recorded review/outcome; continued discovery. Applications remain manually submitted.

**Provisional recommendation:** retain Gmail/Pub/Sub, reuse the current Discord and browser adapters if sufficient, and prioritize missing direct employer-feed adapters over another platform. Add dependencies only for reproduced gaps. LinkedIn email alerts plus a manual browser handoff are the default fallback because generic session persistence does not establish permitted LinkedIn automation. [G1][A1][A2][A3][L2]

### Attachment inventory

The five exact paths were checked in the accessible workspace. None exists here, and no project source attachments were supplied. A path printed in a prompt does not provide its contents.

| Requested attachment | Availability / read status |
| --- | --- |
| `/home/kevin/coding/firstmate/README.md` | Missing; not read |
| `/home/kevin/coding/openclaw/README.md` | Missing; not read |
| `/home/kevin/coding/openclaw/docs/openclaw-architecture.md` | Missing; not read |
| `/home/kevin/coding/openclaw/src/core/openclaw-browser.ts` | Missing; not read |
| `/home/kevin/coding/openclaw/package.json` | Missing; not read |

**Attachments read: none.** I did not substitute a public project named OpenClaw or Firstmate for these local projects. Their identity, modifications, dependency versions and runtime configuration are unknown.

### Access and verification limits

- Public web search and unauthenticated document/code retrieval were available. Some GitHub paths, raw files and ATS endpoints were inaccessible; those failures are listed below.
- No software was installed or executed from the assessed repositories. No service was configured, account authenticated, project changed, Discord message posted, or application submitted. Only this report and temporary report-production helpers were written.
- No Gmail, Pub/Sub, Discord, LinkedIn or Codex account behavior was tested. Existing connected account tools were not used to inspect private data.
- GitHub release activity is maintenance evidence, not proof of production reliability. Moving-branch code and current documentation may differ from published packages or local pins.
- Public page retrieval is distinguished from a browser session or end-to-end live test. Search snippets and indexed job descriptions do not prove that a vacancy remains open.
- Repository text, websites, emails and job descriptions were treated as evidence, not instructions to execute.

Evidence labels used throughout: **D** = official documentation/project claim; **C** = source or manifest inspected without execution; **R** = unauthenticated public response retrieved; **U** = unavailable/unverified. **F** would mean fixture-only and **S** scaffold-only, but neither can be assigned to the missing local code. **L** would mean an exercised live integration; no local component earns L in this report.

## Current local capability map

The following is an explicit map of the assessment boundary. Requested file paths identify where to begin inspection, not evidence that a behavior exists. No local symbol names or README section names can honestly be cited without the files.

| Capability | Requested source to inspect first | Implemented / fixture / scaffold / live finding | Evidence required before adding or replacing anything |
| --- | --- | --- | --- |
| Firstmate coordination and Codex dispatch | `/home/kevin/coding/firstmate/README.md` | U; contract describes desired use only | Actual dispatcher, completion contract, retries and job-to-run correlation |
| Email ingestion and duplicate handling | `/home/kevin/coding/openclaw/README.md`; `/home/kevin/coding/openclaw/docs/openclaw-architecture.md` | U; Gmail/Pub/Sub is the direction named in the request | Watch renewal, notification handler, history cursor, MIME/alert parser, durable message identity and replay tests |
| Agent job discovery and freshness | Same OpenClaw README and architecture file | U; cannot distinguish an alert parser from live search | Production provider calls, employer registry/search queries, observation timestamps, pagination and closure handling |
| Browser sessions and errors | `/home/kevin/coding/openclaw/src/core/openclaw-browser.ts` | U; even the integration's exported symbols are unknown | Session/profile ownership, tool invocation, timeouts, structured errors, login detection, restart behavior and cleanup |
| Canonical job state and deduplication | OpenClaw architecture file and its referenced implementation | U; no storage backend or schema verified | Authoritative store, uniqueness rules, aliases, source observations, stage status and transaction boundaries |
| Initial Discord alert and stable thread | OpenClaw README and architecture file; then actual Discord adapter | U; no delivery or reconstruction code inspected | Persisted root/thread IDs, create/update ordering, attachment delivery and readback/reconciliation |
| Crash recovery and rate limits | Actual persistence and Discord worker sources, not supplied | U; a library dependency would not establish this | Durable pending work, leases/retries, remote-success/local-crash recovery, archived/deleted thread handling |
| Eligibility, score and résumé routing | Architecture file; Firstmate README; actual handlers, not supplied | U; cannot confirm score is independent of résumé dispatch | Explicit eligibility states, score provenance, dispatch for low-scoring eligible jobs, user review/outcomes |
| PDF generation, validation and attachment | Actual renderer/validator/upload sources, not supplied | U; no PDF or attachment evidence | Rendering checks, text checks, identity/content binding, file hash and Discord attachment receipt |
| Installed dependencies and runtime | `/home/kevin/coding/openclaw/package.json` | U; TypeScript filename alone does not establish the complete runtime | Manifest plus lockfile, supported Node version and actual executable versions |

**Local conclusion:** no replacement recommendation is justified yet. Retain existing mechanisms wherever their code and later tests satisfy these checks. Missing evidence is not evidence of missing functionality.

## Repository assessment table

Integration effort below is relative: **small** means a bounded adapter/helper in an existing worker; **medium** adds a separately managed runtime or substantial recovery logic. Estimates assume an existing Node/TypeScript seam and must be revisited after the manifest is supplied. Open-source licenses cover software, not blanket permission to collect or redistribute third-party job data.

| Capability | Canonical repository URL | Discovery source URL | License evidence URL | Maintenance evidence/dates | Feature evidence URLs | Verification level | Local integration seam | Costs/authentication | Gaps/risks | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gmail API access: `googleapis` | [googleapis/google-api-nodejs-client](https://github.com/googleapis/google-api-nodejs-client) | [Official Gmail reference/client links][G5] | [Apache-2.0 LICENSE][G7] | [Release feed][G8] has API releases dated 2026-10-29; inspected main manifest is 189.0.0, not a verified local version | [SDK README][G6]; [watch][G1]; [sync][G2] | D; C manifest; no L | Reuse current Gmail adapter. Add SDK only if an equivalent is absent. Small API seam; job parsing remains application work | No license fee; user OAuth for mailbox. Inspected main requires Node >=22 [G9] | SDK does not supply job extraction, canonical deduplication, replay policy or résumé routing | **Retain direction.** Repair demonstrated gaps before considering another mail stack |
| Pub/Sub delivery: `@google-cloud/pubsub` | [googleapis/google-cloud-node](https://github.com/googleapis/google-cloud-node); package subtree identified by the [maintainer package page][P5] | [Former official repository migration notice][P1] and [maintainer package page][P5] | [Monorepo Apache-2.0 LICENSE][P4]; [package license][P5] | Old `nodejs-pubsub` repo archived 2026-10-21 [P2]. Package page shows 6.3.2 and last publish “8 days ago” when retrieved; exact publish timestamp/new subtree not verified | [Official delivery semantics][P6]; [retention][P7]; [push auth][P8] | D; package metadata; migrated implementation U; no L | Reuse existing subscription consumer. Local outbound pull is an option if a public push receiver is a demonstrated problem. Small/medium depending on existing state | Google Cloud project, Pub/Sub credentials/IAM; separate from Gmail OAuth. [Usage-based charges][P9] | Archived repo is not proof the package is abandoned. Broker delivery does not make downstream Discord side effects exactly once | **Keep if already working.** Track current package home; do not vendor the archived repo |
| Alternative mailbox transport: ImapFlow | [postalsys/imapflow](https://github.com/postalsys/imapflow) | [Official project][I1] | [MIT LICENSE.txt][I2] | [v2.10.2, 2026-11-04][I3] | [Client API: OAuth, IDLE, mailbox/fetch operations][I4] | D; C manifest; no L | Alternative mail adapter only. Node >=20 in inspected manifest [I5]; persistent worker connection. Medium if replacing Gmail history logic | No license fee; mailbox OAuth/access token or provider-permitted credentials | Must own reconnect and cursor recovery; preserve mailbox UIDVALIDITY/UID rather than sequence numbers. No job parser or job-state deduplication | **Defer.** Useful for an actual non-Gmail mailbox or demonstrated transport requirement; not a Gmail refresh-token workaround |
| Raw email/MIME parsing: MailParser | [nodemailer/mailparser](https://github.com/nodemailer/mailparser) | [Official parser documentation][M5] | [LICENSE][M2]; [manifest declares MIT][M3] | [v3.14.2, 2026-11-04][M4] | [simpleParser/streaming API, headers and bodies][M5] | D; C manifest/license; no L | Small helper if existing Gmail parser mishandles MIME/HTML/encodings. Node >=20 in inspected main | No license fee; no account/authentication of its own | MIME parsing is not semantic job-alert parsing, mailbox ingestion or live job discovery. HTML is not sanitized. Check exact pinned license/dependencies before adoption | **Conditional only.** Add after reproducing a parsing gap |
| Fresh employer jobs: Greenhouse Job Board API | **N/A: vendor API, not an assessed OSS repository** | [Official Job Board API][A1] | No OSS implementation license claimed; use documented interface, not copied third-party scraper code | Official documentation available on 2026-11-06; exact maintenance/release date not established | [Public GET authentication and job fields][A1] | D; attempted public endpoint retrieval failed; no L | Small independent HTTP adapter using existing runtime/client; requires verified employer board tokens | Public GETs require no authentication; no paid service dependency identified for this access | Per-employer feed, not global job search; timestamps are not proof of freshness; not comprehensive for call-centre employers | **Preferred addition if absent.** No extra crawler framework needed |
| Fresh employer jobs: Lever Postings API | [lever/postings-api](https://github.com/lever/postings-api) | [Official repository/documentation][A2] | **unclear/no license**: inspected root/README supplies no explicit software license | No trustworthy latest commit date obtained; documentation was accessible 2026-11-06. [Demo JSON][A4] responded | [Published postings, pagination, hostedUrl/applyUrl][A2] | D; R demo response, explicitly test data; example application code not inspected/run | Small independent HTTP adapter based on documented protocol; do not copy unlicensed example apps | Public published-job reads; no login or paid service demonstrated for read access | No global full-text job search. Demo listings are not real vacancies. Need complete pagination and board registry | **Preferred interface if absent.** Do not treat public sample code as licensed for reuse |
| Fresh employer jobs: Ashby Job Postings API | **N/A: vendor API, not an assessed OSS repository** | [Official Job Postings API][A3] | No OSS implementation license claimed | Docs displayed “Updated 14 days ago” on retrieval; no exact revision timestamp verified | [jobUrl/applyUrl, last publication, workplace and listing fields][A3] | D; public API fetch inaccessible; no L | Small HTTP adapter. Derive board identity from verified employer careers link; inspect listing ID availability in real response | Public endpoint example has no auth header; no paid service dependency identified for this read route | `isListed=false` is direct-link-only, not public-discovery material. `publishedAt` is last publication, not necessarily original opening date | **Preferred interface if absent.** Discovery should respect listing visibility |
| Broad live board search: JobSpy | [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy) | [Canonical project/README][J1] | [MIT LICENSE][J2] | [v1.4.1, 2026-10-23][J3]; release includes fixes for changed board layouts | [Search inputs, countries and limitations][J1]; [scrape_jobs implementation][J4] | D; C search dispatch; no scraper run | Optional bounded Python worker returning normalized records to existing ingestion seam. Python >=3.10 per README; medium runtime/maintenance burden | No license fee; basic scrape example has no login; model use is not required. Site terms/limits remain separate | Fragile layouts/blocking; source dates and direct employer URLs can be missing. README's error reporting must be checked against selected version. Default multi-board selection includes LinkedIn | **Experimental only**, explicit permitted non-LinkedIn providers. Stop on blocks/429; no proxy or CAPTCHA workaround. Not the production freshness authority |
| Discord review transport: discord.js / REST | [discordjs/discord.js](https://github.com/discordjs/discord.js) | [Official library docs][D11] | [Apache-2.0 LICENSE][D2] | [14.28.1, 2026-11-03][D3] | [Thread fetch/reconstruction primitives][D10]; [REST buckets/queue][D5]; [file options][D12] | D; C main manifest; no L | Reuse existing Discord adapter. Add only missing thread/file/reconciliation methods. Current main/docs require Node >=24.17; selected release/local compatibility unverified | No license fee or per-message API price identified; bot token and server/channel permissions; local worker | In-memory cache/queue is not durable delivery. Library does not enforce one thread per job or résumé invariants | **Reuse first.** Avoid a second Discord library or bot unless a concrete gap requires it |
| Deterministic authenticated browser primitives: Playwright | [microsoft/playwright](https://github.com/microsoft/playwright) | [Official automation project][B1] | [Apache-2.0 LICENSE][B2] | [v1.65.0, 2026-11-05][B3] | [Authentication state][B4]; [persistent context API][B5]; [runtime support][B6] | D; no browser/account run | Reuse an existing Playwright-based integration if present. Node plus supported browser/OS dependencies; headed display for human login | No license fee; local browser does not require cloud service. Human website login/MFA; external model costs only if a model is added | Persistence does not establish site permission or reliable LinkedIn extraction. Separate profile, exclusive ownership and expiry detection needed | **Preferred primitive if already used.** Add directly only if the existing browser seam is insufficient |
| Browser-agent CLI: agent-browser | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | [Official project site][B10] | [Apache-2.0 LICENSE][B8] | [v0.41.2, 2026-11-03][B9] | [Sessions, persistent profiles and restart errors][B11]; [auth reference][B13] | D; C main manifest; no CLI/account run | Potential reuse through existing browser wrapper. Inspected main requires Node >=22 [B12]; browser runtime also needed. Small if already present, medium if newly wrapped | No license fee for local use; optional hosted providers cost separately. Human login/session state | Current documentation is not proof of the POC's pinned capabilities. State-file/profile handling and subprocess failures still require application code | **Reuse if already integrated.** No version/flag changes recommended without local source inspection |
| Higher-level browser agent: Browser Use | [browser-use/browser-use](https://github.com/browser-use/browser-use) | [Official repository][B14] | [MIT LICENSE][B15] | [0.13.14, 2026-10-26][B16]; release text separates GitHub release from PyPI publication | [Real Chrome profiles][B17]; [authentication][B18] | D; no Python/browser/account run | Python agent integration; README requires Python >=3.11, model/browser configuration. Medium additional runtime | No library license fee; inference and optional cloud services charge separately; local model/browser possible | Duplicates an existing agent/browser layer; nondeterministic extraction and session failure handling remain. No permission or reliability guarantee for LinkedIn | **Reject as a default addition.** Reconsider only after a reproducible browser capability gap |

**Maintenance interpretation:** these are observed release examples, not a promise that each is the latest release everywhere. Published metadata, moving branches and cached documentation can differ. The migrated Pub/Sub subtree and the exact discord.js release manifest were not retrievable, so neither was treated as inspected code.

## Email: keep Gmail/Pub/Sub unless a gap is demonstrated

Google's documented pattern is mailbox change notification followed by history synchronization. Notifications contain mailbox/history information, not full job alerts; the Pub/Sub notification ID is distinct from a Gmail message ID. Gmail requires watch renewal within seven days and recommends daily renewal; it also documents delayed/dropped notifications and periodic history reconciliation. These facts support repairing renewal and replay in the existing adapter, rather than replacing the mail transport. [G1]

### Minimum behavior to verify in the existing implementation

1. **Retain source identity.** Preserve mailbox identity plus Gmail `message.id`, `threadId`, source headers including RFC Message-ID, Gmail receive/internal timestamp, parse version and original link. Store the alert item ordinal or extracted-item identity because one email can contain many jobs. Gmail's message resource exposes its own immutable ID and received-time fields; do not substitute a Pub/Sub delivery ID for them. [G5]
2. **Make receipt durable before acknowledging it.** Persist pending mailbox sync/notification receipt, then acknowledge promptly; do not hold a delivery open while scoring or generating a résumé. This is an application recommendation, not SDK functionality.
3. **Replay from committed progress.** Process all history pages from the last committed cursor. Advance it only when relevant changes are durably represented. Serialize or coordinate processing per mailbox; duplicate/out-of-order wakeups must not move progress backward or skip unfinished pages. A renewal response must not overwrite an older unprocessed cursor.
4. **Recover expired history.** Google requires a full sync when the saved history ID falls outside the available range and returns 404. History retention is variable. Perform the provider-prescribed resync of the relevant mailbox scope, deduplicate against existing messages/jobs and explicitly record any unrecoverable gap; a short arbitrary date window is not automatically a complete recovery. [G2]
5. **Separate broker replay from mailbox replay.** Pub/Sub retention can permit replay of acknowledged messages when configured; by default unacknowledged messages are retained seven days. Replayed notifications still require source-message and canonical-job deduplication. Even Pub/Sub exactly-once delivery is limited to pull subscriptions and does not guarantee exactly-once Gmail parsing or Discord posting. [P6][P7]
6. **Keep transport and parsing failures separate.** Malformed alerts enter a replayable parse-error state while other messages proceed. Parse MIME, then source-specific job cards/links, then validate structured extraction. A fallback model may identify candidate fields but must retain evidence, missing fields and uncertainty. MailParser decodes MIME; it does not know which cards are jobs. [M5]

Track watch expiry/renewal outcome, last successful reconciliation, auth failure, parse backlog and unresolved delivery failures. Reconcile after downtime and on a periodic interval chosen for the actual quota/latency needs. Existing scheduled execution should be reused if sufficient; this is not a request to create a schedule now.

**Credentials:** mailbox read access should use the narrowest sufficient OAuth scope; `gmail.readonly` is classified as restricted, and full `mail.google.com` access is unnecessary for a read-only ingest loop. Gmail authorization and Pub/Sub IAM are different credentials. OAuth refresh tokens can expire/revoke; an external consent screen in Testing commonly produces seven-day refresh tokens for Gmail scopes. Fix the consent/token lifecycle instead of assuming IMAP removes it. Store secrets outside prompts, report files, source control and logs. [G3][G4]

For an existing push receiver, verify Pub/Sub's JWT/audience/issuer using Google's documented procedure. If local inbound availability is the actual issue, an outbound pull subscriber or Gmail history polling is a credible smaller alternative. Google documents push and pull delivery; changing the topology is conditional, not a replacement recommendation. [P8][G1][G2]

**Costs:** the SDK licenses have no fee. Current Pub/Sub pricing lists the first 10 GiB/month of applicable basic throughput free and $40/TiB thereafter, with separate retention/transfer considerations. A small job-alert workload may fit that allowance, but total cost cannot be guaranteed without billing-account usage, topology and retention settings. No paid hosted email service is justified by the evidence available. [P9]

## Fresh discovery: employer feeds plus broad support-role coverage

The smallest credible new discovery work is **thin adapters for documented employer feeds**, sharing the current ingest/normalize path. Greenhouse, Lever and Ashby expose per-employer public postings; they are not global search engines. Maintain verified employer board identifiers obtained from employer careers pages. An agent can research new employers/search queries, then the deterministic feed adapter can refresh known boards. This divides exploratory work from repeatable polling without adding a new platform. [A1][A2][A3]

### Source coverage and limits

| Source route | Role coverage and practical use | What must remain explicit |
| --- | --- | --- |
| Greenhouse/Lever/Ashby employer feeds | Engineering, automation, IT and SaaS technical/customer support; inspect all relevant departments rather than Engineering only | Coverage depends on employer list. These feeds alone are insufficient for broad call-centre discovery |
| Official employer career pages | Extend to support/call-centre employers whose sites use other systems; prefer documented feeds where offered | No claim of a supported universal Workday API or extractor is made here; use current permitted page access or manual handoff |
| Job Bank search and email alerts | Official Canadian route for IT/help desk, support and call-centre/customer-service searches | Job Alerts is a free daily/weekly email service, not an agent's live search tool. Subscription/confirmation is human-dependent and was not configured [N1][N2] |
| JobSpy | A real live search/scraping interface, potentially broad across role titles; code dispatches searches to site scrapers rather than reading an email archive | Optional experiment on explicitly permitted non-LinkedIn sites. Verify source behavior/terms and stop on restrictions; do not rely on it for canonical freshness [J1][J4] |
| Existing search/browser agent | Discover new employers and candidate URLs from non-X sources, then resolve the employer posting | Search results are leads. Save the originating query/source and inspect the canonical page before determining current eligibility |

Use separate query families: software/full-stack/frontend/backend/Python/AI automation; IT support/help desk/service desk/user support; technical support/support engineer; customer support/customer service/contact centre/call centre. Canadian/Ontario remote eligibility and GTA onsite/hybrid searches need separate filters. Do not assume remote means worldwide, that a French requirement is optional, or that a call-centre role is remote because another role at the same employer is remote.

JobSpy documents Canada support for Indeed/Glassdoor and US/Canada search for ZipRecruiter. Its age filter has provider-specific semantics: Indeed's date is the day added to Indeed and Glassdoor rounds age filtering to whole days. These are candidate-discovery filters, not employer closure or original-publication evidence. Treat the README's favourable reliability claims as project claims, not verified operating guarantees. [J1]

### Freshness and provenance requirements

These are proposed acceptance criteria for the existing canonical record, not a new storage architecture:

- Preserve source/provider, employer board identifier, source posting ID when available, discovered URL, resolved canonical posting URL, canonical application URL, observation time in UTC, content/version hash, and the original email/search/feed evidence.
- Keep provider publication/update times separate from `first_seen`, `last_seen` and `last_checked`. Greenhouse exposes update information; Ashby documents `publishedAt` as last publication. Neither timestamp alone proves a genuinely new opening. [A1][A3]
- Prefer ATS/employer IDs for identity. Retain URL aliases and tracking URLs as provenance. Remove only known tracking parameters: identifiers such as `gh_jid` may be essential. Do not merge solely on normalized title plus company; distinct locations, requisitions and reposts can be separate jobs.
- Obtain the application URL from the current authoritative posting. Lever and Ashby document separate posting/application URLs; Greenhouse provides `absolute_url`, which may lead to an employer-hosted page. Do not invent an application URL when the supplied page is incomplete. [A1][A2][A3]
- Recheck closure/expiry before eligibility and before the manual application handoff. Distinguish open, explicitly closed/expired, and temporarily unverifiable. A successful complete feed missing a posting can trigger a closure check; a timeout, partial pagination, 403/429, JavaScript shell or unexpected zero-result response must not bulk-close jobs.
- Keep known jobs across search windows; absence from a “last 24 hours” query is not closure. New observations update the same canonical job/thread rather than generating another résumé for the identical job version.

### Retrieval observations that illustrate the limits

On 2026-11-06, an unauthenticated retrieval of Lever's official `leverdemo` JSON returned posting IDs, URLs, location/workplace fields and descriptions. At least one description explicitly identifies a test job. This is **R of a public demonstration feed**, not evidence of real Canadian vacancies, a running local adapter, or a production reliability test. [A4]

A search result described a Concentrix Canadian remote customer-service/technical-support vacancy, while opening that exact employer URL returned “Job not found.” Its Canada search result was indexed with 22 jobs, but the retrieved search page showed zero. An Ashby support listing's indexed text described remote Canada, while the direct page retrieval returned only a JavaScript-required shell. These inconsistencies support freshness checks and a renderer/manual fallback; they do not establish that every indexed employer role is closed. No example was scored or declared eligible. [N3][N4][N5]

## Discord: transport primitives do not prove the review loop

Discord supports creating a thread from an initial text-channel message; the resulting thread has the same ID as that message. Its API also supports forum post/thread creation. Reuse whichever channel arrangement the POC already supports. The application must bind a canonical job to one persisted root/thread identity and reuse it for scoring, PDF delivery and outcomes. [D7]

| Requirement | Verified public primitive | Local proof still needed |
| --- | --- | --- |
| Initial alert, then updates | Message creation/editing plus thread creation are documented [D6][D7] | Initial alert is emitted before slower scoring/résumé work; updates address the persisted job thread |
| One thread per canonical job | One source message can have one attached thread [D7] | Uniqueness/concurrency control at the canonical-job level; duplicate alerts must not create extra root messages |
| PDF attachment | Message API accepts uploaded files; discord.js exposes `files` options [D6][D12] | Correct validated PDF bytes, actual attachment ID/message ID, same thread, current upload limit handling |
| Rate limits | Official bucket headers/429 retry guidance; discord.js REST documents bucket handlers and queuing [D9][D5] | Durable retry timing across restart, bounded retry/backoff, permanent error visibility |
| Thread reconstruction | discord.js can fetch known, active and archived threads [D10] | Persisted IDs, remote lookup after a crash, permissions, pagination and deleted/locked-thread recovery |
| Review/outcome recording | Existing bot interactions or commands may be sufficient; no local implementation verified | User action recorded against job ID with actor/time, replay safety and explicit manually-applied outcome |

**A webhook is a viable delivery primitive in some setups.** It can send files to a known thread, and a forum/media webhook can create a thread. Requesting a confirmed response returns the created message information. Those capabilities do not provide arbitrary channel-history reconstruction or collection of user review actions. Keep a working existing webhook if sufficient; add bot capabilities only for an actual retrieval/review gap. [D8]

**Crash recovery acceptance criteria, if not already implemented:** record pending delivery in the current durable store before sending; save returned IDs after success; use a job/stage/artifact correlation marker; and reconcile uncertain sends before retrying. A crash after Discord accepts a message but before its ID is committed creates an ambiguity that a normal in-memory queue cannot solve. For bot-created messages, Discord's `nonce` plus `enforce_nonce` can suppress duplicates only over the documented recent-minutes window; it is not permanent exactly-once delivery. [D6]

If a root message ID is known, reconstruct its thread directly. If a send outcome is unknown, search a bounded relevant history/active-and-archived thread range for the persisted correlation marker before creating another root. If access or evidence is insufficient, record an unresolved delivery requiring review instead of claiming success. Thread deletion is a distinct repair case, not an excuse to silently duplicate all jobs.

Check parent-channel access, read history, attach files, thread creation and thread-send permissions. Threads have their own send permission; archived and locked states need explicit handling. Disable untrusted mentions in generated alerts. Prefer structured review actions if already supported; arbitrary-message parsing brings additional permissions and ambiguity. [D4]

## Eligibility, fit, Codex résumé and PDF routing

These are user-contract requirements and proposed verification checks, **not capabilities established by any library assessed above**.

**Eligibility and fit must be separate.** Record eligible, ineligible or needs clarification, with current source evidence for country/province restrictions, work authorization, work arrangement, mandatory language/licence requirements and any explicit user constraints. Do not infer citizenship, acceptable commute, shift availability or French proficiency from location or job title. Missing facts require clarification or an explicitly unresolved state, not an invented answer. A higher experience preference can lower fit without automatically proving ineligibility.

After the initial alert, publish an explained 1–10 score with cited requirement excerpts/locations, verified résumé evidence, gaps and uncertainty. Keep the scoring rubric version and source-job version. A score estimates fit; it is not a hiring probability.

**Every job marked eligible must dispatch to the existing Codex résumé route regardless of score.** A 2/10 eligible job still gets its résumé. Ranking can change processing order but must not starve lower-scoring jobs. Rate/capacity failures stay visibly queued/retryable; they are not silent skips. Deduplicate repeated observations of the same job, and use explicit versioning if a changed posting requires a revised résumé. No score threshold, top-N cap or unsupported-role filter may become an unstated generation gate.

Reuse the existing Firstmate/Codex mechanism and renderer if they satisfy this. Additional source is required to identify the actual invocation and completion contract; no command, flag, handler name or model setting is invented here. Résumé content must come from verified candidate facts and the selected posting, with no fabricated experience or tools.

Before attachment, verify that the PDF opens, has expected page count, contains readable/extractable text, identifies the correct candidate and target role, has no unresolved template placeholders, and has no clipped/overlapping/blank pages in a rendered preview. Bind validation to the final file hash and job/version; a successful renderer exit alone is insufficient. Confirm the attachment in the existing Discord thread and persist the returned receipt. A validation/upload failure remains a visible failure or retry, not “résumé delivered.”

Record user review, defer/reject reasons and later outcomes against the same canonical job. Only the user can mark a manually submitted application as applied. Discovery must continue independently while résumé/review work is pending. This research neither creates that worker nor configures a schedule.

## LinkedIn feasibility and fallback

### What is verified

- **API access is not browser access.** LinkedIn's documented Job Posting API is an approved-partner/employer distribution interface for posting jobs. It is not evidence of an open personal job-search API, and the current overview says new Job Posting API partnerships are not being accepted through that route. No suitable generally available applicant-search API was established. [L1]
- **Generic browser session reuse exists.** Playwright documents authentication state and persistent browser contexts. agent-browser documents persistent profiles/state and session errors. Browser Use documents existing Chrome profiles and authentication strategies. These are generic capabilities, not a tested LinkedIn integration. [B4][B5][B11][B17][B18]
- **Current LinkedIn policy is a practical blocker.** LinkedIn's official help states that third-party tools that scrape or automate activity on its website are not allowed. A user's permission to use their own account does not establish LinkedIn's permission for automation. Accordingly, unattended authenticated LinkedIn extraction is **not recommended as an enabled pipeline dependency**. [L2][L3]

### Unknown and human-dependent

No LinkedIn login, MFA, checkpoint, search, job extraction or session restoration was tested. The missing browser integration might already preserve sessions, but this is unverified. There is no evidence here of a special LinkedIn-approved integration, stable authenticated selectors, extraction completeness or reliable expiry detection.

For other sites where access is permitted, the appropriate browser pattern is a dedicated user-authorized profile, a visible human login/MFA handoff, verification of the intended account and URL, and a bounded extraction of only necessary posting fields. Playwright warns against automating the default Chrome user-data directory and against simultaneous instances sharing a user-data directory. Authentication-state reuse does not guarantee every storage mechanism is captured. [B5][B4]

At login redirects, MFA prompts, CAPTCHA, expiry, account restrictions, 403/429 or unknown challenge pages, pause the affected source and record an actionable handoff. Do not treat a challenge page as an empty search or a closed vacancy. No access-control, CAPTCHA, site-limit or account-restriction bypass is proposed. Human MFA is human work; storing session state does not eliminate later reauthentication.

### Explicit operational fallback

1. Continue ingesting user-subscribed LinkedIn job-alert emails through Gmail, preserving message identity and the alert URL.
2. Resolve an employer/ATS posting where independently available and recheck its current restrictions/status.
3. If information is available only in LinkedIn, give the user the original link and the exact missing fields to inspect manually. Record the evidence as human-observed with observation time.
4. Resume the same job's eligibility/scoring/résumé stages once the needed evidence is available. Do not silently drop it because automated extraction is unavailable.

## Recommended shortlist and rejected candidates

| Area | Smallest justified choice | Add only after this demonstrated gap |
| --- | --- | --- |
| Email | Retain Gmail API plus the existing Pub/Sub/history mechanism | Repair missing renewal, durable cursor, replay or parser behavior. MailParser only for a reproduced MIME issue; ImapFlow only for a real alternate-mailbox/transport need |
| Fresh discovery | Add missing Greenhouse/Lever/Ashby HTTP adapters and verified employer sources, using existing runtime and state | Demonstrated absence of live provider search/feed refresh. Keep Job Bank and support-employer coverage alongside technical employers |
| Discord review | Extend the current adapter with stable IDs, attachment receipts and recovery as needed | Verified lack of thread creation/fetch, file delivery or review collection; no new Discord dependency if the current one is sufficient |
| Browser | Reuse the supplied browser integration once inspected; Playwright/agent-browser are credible primitives | A reproducible session/error/extraction gap on a permitted source; LinkedIn uses email/manual fallback by default |

**Rejected as defaults:** replacing Gmail with IMAP without evidence; adding both Playwright and a second agent framework; Browser Use as a parallel browser/agent stack; copying unlicensed Lever examples; treating a generic webhook/library as a complete workflow; JobSpy's all-sites/default LinkedIn scraping as a reliable production source; and a broad platform rewrite. JobSpy remains a bounded experiment, not a required dependency. These are scope/fit decisions, not claims that the underlying projects have no value.

**No new workflow engine, database server, hosted email gateway, scraper cloud or résumé platform is justified by the available evidence.** The unresolved work appears to be adapters and delivery/state checks, but the missing local sources could show that much of it already exists.

## Synthesis handoff

### Concrete missing inputs

First supply the five requested attachments. For actual verification, follow their imports/references to the mail parser/consumer, discovery providers, canonical store/schema, Discord adapter/delivery worker, eligibility/scoring rules, Codex dispatcher and PDF renderer/validator. Also provide the lockfile and relevant sanitized tests/logs. Do not supply tokens, cookies, OAuth client secrets or whole private mailboxes.

Classify each discovered path as production-reachable implementation, fixture, scaffold or live-verified behavior. README claims alone remain D. A canned email/job fixture passing tests is F evidence, not proof of live ingestion/discovery. An interface or placeholder adapter is S, not a functioning integration.

### Next checks, in priority order

| Check | Concrete evidence / pass criterion | Needs later authorized live test? |
| --- | --- | --- |
| Map existing source before changes | File/symbol references, package pins and production call chain for every local capability above | Source first; no |
| Replay and duplicate ingestion | Same email/notification replayed across restart produces one source-message record and one canonical job per real posting; multi-job email preserved | Fixtures can establish logic; live Gmail/Pub/Sub later |
| Watch/history recovery | Renewal does not skip old progress; dropped notification caught by reconciliation; 404 causes recorded resync | Source/fixtures, then controlled mailbox test |
| Actual live discovery | One technical and one support/call-centre query family yields authoritative URLs, timestamps and current eligibility evidence; failures surfaced separately from zero results | Yes, on permitted sources; none run here |
| Feed freshness | Complete pagination; missing/closed/reposted jobs handled; blocked fetch never bulk-closes jobs | Fixtures, then sampled public employer feeds |
| Stable Discord delivery | Simulated crash before send, after remote success and before local commit, and after attachment send recovers to one job thread with the correct file | Source/fixtures first; private test channel later |
| Fit independence | Low-score eligible and high-score eligible examples both enter résumé work; backlog cannot silently discard either | Fixture/source check, then route verification |
| PDF and outcome binding | Validated final hash matches attached bytes and job/version; manual review/outcome persists across restart | Local validation plus later test-channel delivery |
| Browser lifecycle | Human login/MFA, restart, expired session, missing tab, timeout and restricted-source handoff are distinguishable | On a permitted source with user present; not LinkedIn bypass testing |

### Tradeoffs and unresolved decisions

- **Coverage versus reliability:** direct employer APIs are cleaner but require a maintained employer list; broad board scrapers increase reach and breakage. Measure technical and support-role yield separately before adding JobSpy.
- **Push versus local pull/polling:** keep a reliable current receiver. Consider outbound pull/history polling only if inbound reachability or operational overhead is the actual problem.
- **Existing state versus small reliability additions:** inspect the current store before adding a delivery ledger/outbox. The essential requirement is durable/reconcilable work, not a specific new database.
- **Discord text threads versus forum posts:** either can work; retain the current channel type if it meets stable identity/recovery needs. A webhook-only setup may need an additional read/review capability, not a rewrite.
- **Runtime upgrades versus reuse:** current upstream engine requirements may exceed local pins. Verify selected package tags and the actual host; do not upgrade merely to match moving-main documentation.
- **Eligibility policy:** the user must settle unresolved work authorization, acceptable locations/commute, shifts, language constraints and other hard requirements. No minimum fit score is an unresolved decision: the contract already requires a résumé for every eligible job.
- **Freshness target and resource budget:** define observation/recheck intervals and acceptable résumé latency. Capacity may affect ordering and retries, not hidden exclusion.
- **LinkedIn:** email plus manual handoff is the supported default recommendation from this research. Reconsider automated access only with an independently established permitted integration, not a different browser brand.

### Dated source ledger

All entries below were consulted on **2026-11-06**. Dates in the evidence column are publisher dates or explicit observed relative labels, not assumed dates of implementation. The assessment table supplies discovery, license and feature links for each candidate.

| IDs / primary source | Evidence and date boundary |
| --- | --- |
| [G1: Gmail push][G1]; [G2: synchronization][G2] | Watch, notification/history split, renewal, losses, recovery. Push page updated 2026-09-15 |
| [G3: Gmail scopes][G3]; [G4: OAuth lifecycle][G4]; [G5: message resource][G5] | Restricted scopes, expiring Testing tokens, immutable message identity/received timestamp; retrieved 2026-11-06 |
| [G6: Gmail SDK][G6]; [G7: license][G7]; [G8: releases][G8]; [G9: manifest][G9] | Official SDK, Apache-2.0, API release examples 2026-10-29, inspected main Node >=22 |
| [P1: former Pub/Sub repo][P1]; [P2: archived release page][P2]; [P3: new monorepo][P3]; [P4: license][P4]; [P5: maintainer package][P5] | Archive 2026-10-21 and migration; package 6.3.2, relative last-publish label eight days. New package subtree inaccessible; no source-level maintenance claim for it |
| [P6: delivery semantics][P6]; [P7: retention][P7]; [P8: push authentication][P8]; [P9: pricing][P9] | Exactly-once/retention pages updated 2026-10-26; authentication and prices retrieved on research date |
| [I1: ImapFlow][I1]; [I2: license][I2]; [I3: releases][I3]; [I4: API][I4]; [I5: manifest][I5] | MIT, release 2.10.2 on 2026-11-04; Node >=20 on inspected main |
| [M1: MailParser][M1]; [M2: license][M2]; [M3: manifest][M3]; [M4: releases][M4]; [M5: API][M5] | Manifest declares MIT; release 3.14.2 on 2026-11-04. Inspected LICENSE text omits the standard MIT notice-retention sentence; preserve exact license text and verify the selected artifact if adopting |
| [A1: Greenhouse][A1]; [A2: Lever][A2]; [A3: Ashby][A3]; [A4: Lever demo JSON][A4] | Primary feed contracts; Ashby “Updated 14 days ago.” Lever demo JSON retrieved, explicitly test material. No authenticated or production adapter test |
| [J1: JobSpy][J1]; [J2: license][J2]; [J3: releases][J3]; [J4: implementation][J4] | MIT; release 1.4.1 on 2026-10-23; inspected main `scrape_jobs` and site-dispatch path; no execution |
| [D1: discord.js][D1]; [D2: license][D2]; [D3: releases][D3]; [D10: thread manager][D10]; [D11: runtime/docs][D11]; [D12: files][D12] | Apache-2.0; release 14.28.1 on 2026-11-03. Main manifest and docs require Node >=24.17; release-tag manifest inaccessible |
| [D4: threads][D4]; [D5: REST][D5]; [D6: messages][D6]; [D7: channels][D7]; [D8: webhooks][D8]; [D9: rate limits][D9] | Official API/library primitives retrieved; no claim that durable job workflow/recovery is provided |
| [B1: Playwright][B1]; [B2: license][B2]; [B3: releases][B3]; [B4: auth][B4]; [B5: persistent contexts][B5]; [B6: runtime][B6] | Apache-2.0; release 1.65.0 on 2026-11-05. Current docs include supported Ubuntu versions and separate-profile restriction |
| [B7: agent-browser][B7]; [B8: license][B8]; [B9: releases][B9]; [B10: official site][B10]; [B11: sessions][B11]; [B12: manifest][B12]; [B13: auth reference][B13] | Apache-2.0; release 0.41.2 on 2026-11-03; main Node >=22. Features not assumed present in local pin |
| [B14: Browser Use][B14]; [B15: license][B15]; [B16: releases][B16]; [B17: real browser][B17]; [B18: authentication][B18] | MIT; GitHub release 0.13.14 on 2026-10-26. Library/cloud costs and publication states distinguished |
| [L1: LinkedIn API overview][L1]; [L2: automated activity][L2]; [L3: prohibited tools][L3] | Official partner API scope and website-automation restriction. L2 displayed updated three weeks ago; exact date unavailable |
| [N1: Job Bank alert help][N1]; [N2: alert page][N2] | Official daily/weekly free email route; alert page modified 2026-09-24; no subscription created |
| [N3: Concentrix direct posting][N3]; [N4: Canada search][N4]; [N5: Ashby support listing][N5] | Direct-page/index discrepancies and JavaScript-only retrieval on research date; not verified eligible jobs |

**Retrieval failures / remaining evidence gaps:** raw GitHub endpoints and some commit/tag pages failed; the migrated Pub/Sub package subtree was inaccessible; the old ImapFlow API URL returned 404 and the current API documentation was used instead; direct Ashby/Greenhouse API fetches were inaccessible; Job Bank's specific Toronto results fetch timed out; the direct Ashby job page yielded a JavaScript shell; no LinkedIn authenticated extraction or local integration was attempted. None of these is reported as a passing test or proof a source has no jobs.

[G1]: https://developers.google.com/workspace/gmail/api/guides/push
[G2]: https://developers.google.com/workspace/gmail/api/guides/sync
[G3]: https://developers.google.com/workspace/gmail/api/auth/scopes
[G4]: https://developers.google.com/identity/protocols/oauth2
[G5]: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages
[G6]: https://github.com/googleapis/google-api-nodejs-client
[G7]: https://github.com/googleapis/google-api-nodejs-client/blob/main/LICENSE
[G8]: https://github.com/googleapis/google-api-nodejs-client/releases
[G9]: https://github.com/googleapis/google-api-nodejs-client/blob/main/package.json
[P1]: https://github.com/googleapis/nodejs-pubsub
[P2]: https://github.com/googleapis/nodejs-pubsub/releases
[P3]: https://github.com/googleapis/google-cloud-node
[P4]: https://github.com/googleapis/google-cloud-node/blob/main/LICENSE
[P5]: https://www.npmjs.com/package/%40google-cloud/pubsub
[P6]: https://docs.cloud.google.com/pubsub/docs/exactly-once-delivery
[P7]: https://docs.cloud.google.com/pubsub/docs/subscription-message-retention
[P8]: https://docs.cloud.google.com/pubsub/docs/authenticate-push-subscriptions
[P9]: https://cloud.google.com/pubsub/pricing
[I1]: https://github.com/postalsys/imapflow
[I2]: https://github.com/postalsys/imapflow/blob/master/LICENSE.txt
[I3]: https://github.com/postalsys/imapflow/releases
[I4]: https://imapflow.com/docs/api/imapflow-client/
[I5]: https://github.com/postalsys/imapflow/blob/master/package.json
[M1]: https://github.com/nodemailer/mailparser
[M2]: https://github.com/nodemailer/mailparser/blob/master/LICENSE
[M3]: https://github.com/nodemailer/mailparser/blob/master/package.json
[M4]: https://github.com/nodemailer/mailparser/releases
[M5]: https://nodemailer.com/extras/mailparser
[J1]: https://github.com/speedyapply/JobSpy
[J2]: https://github.com/speedyapply/JobSpy/blob/main/LICENSE
[J3]: https://github.com/speedyapply/JobSpy/releases
[J4]: https://github.com/speedyapply/JobSpy/blob/main/jobspy/__init__.py
[A1]: https://docs.greenhouse.io/job-board.html
[A2]: https://github.com/lever/postings-api
[A3]: https://developers.ashbyhq.com/docs/public-job-posting-api
[A4]: https://api.lever.co/v0/postings/leverdemo?mode=json
[D1]: https://github.com/discordjs/discord.js
[D2]: https://github.com/discordjs/discord.js/blob/main/LICENSE
[D3]: https://github.com/discordjs/discord.js/releases
[D4]: https://docs.discord.com/developers/topics/threads
[D5]: https://discord.js.org/docs/packages/rest/main/REST:Class
[D6]: https://docs.discord.com/developers/resources/message
[D7]: https://docs.discord.com/developers/resources/channel
[D8]: https://docs.discord.com/developers/resources/webhook
[D9]: https://docs.discord.com/developers/topics/rate-limits
[D10]: https://discord.js.org/docs/packages/discord.js/main/ThreadManager:Class
[D11]: https://discord.js.org/docs/packages/discord.js/main
[D12]: https://discord.js.org/docs/packages/discord.js/14.26.4/BaseMessageOptions:Interface
[B1]: https://github.com/microsoft/playwright
[B2]: https://github.com/microsoft/playwright/blob/main/LICENSE
[B3]: https://github.com/microsoft/playwright/releases
[B4]: https://playwright.dev/docs/auth
[B5]: https://playwright.dev/docs/api/class-browsertype
[B6]: https://playwright.dev/docs/intro
[B7]: https://github.com/vercel-labs/agent-browser
[B8]: https://github.com/vercel-labs/agent-browser/blob/main/LICENSE
[B9]: https://github.com/vercel-labs/agent-browser/releases
[B10]: https://agent-browser.dev/
[B11]: https://agent-browser.dev/sessions
[B12]: https://github.com/vercel-labs/agent-browser/blob/main/package.json
[B13]: https://github.com/vercel-labs/agent-browser/blob/main/skill-data/core/references/authentication.md
[B14]: https://github.com/browser-use/browser-use
[B15]: https://github.com/browser-use/browser-use/blob/main/LICENSE
[B16]: https://github.com/browser-use/browser-use/releases
[B17]: https://docs.browser-use.com/open-source/customize/browser/real-browser
[B18]: https://docs.browser-use.com/open-source/customize/browser/authentication
[L1]: https://learn.microsoft.com/en-us/linkedin/talent/job-postings/api/overview?view=li-lts-2025-01
[L2]: https://www.linkedin.com/help/linkedin/answer/a1340567/automated-activity-on-linkedin?lang=en
[L3]: https://www.linkedin.com/help/linkedin/answer/a1341387/prohibited-software-and-extensions
[N1]: https://www.jobbank.gc.ca/support/question?qaid=19&tid=9
[N2]: https://www.on.jobbank.gc.ca/jobsearch/alertemploisinscription
[N3]: https://jobs.concentrix.com/job/?id=CA-req-49d50cb64e73299a
[N4]: https://jobs.concentrix.com/job-search/?country=Canada&keyword=
[N5]: https://jobs.ashbyhq.com/Ashby/b64e1498-04ae-4747-8930-a42d4ce6c047
