# Night handoff

Plan: /home/kevin/coding/firstmate/data/2026-12-10-budgeted-night/night-plan.md


## Checkpoint 1

- 2026-12-10T17:40:43-05:00 — Started CSC Generation shortlist verification using the Night skill and reviewed card A1. Controller recorded the sole owned Sol Medium turn and 98% weekly remaining; its explicit start gate supersedes the draft clock. Branch: `night/2026-12-10-job-alert-value`. Both job-search checkouts were clean at intake.

- 2026-12-10T17:42:05-05:00 — Recorded the CSC Generation HOLD after 95 seconds. The exact official Lever detail returned HTTP 404. CSC's careers page returned HTTP 200 without the matching title or exact requisition link in its response HTML. Indexed results suggested a match but did not establish fresh availability.
- Proof: `artifacts/shortlist.json` passed the saved-lead checksum, 45-row count, HOLD evidence and next-ID checks. Approved React and server-side HTTP claims were located. Current eligibility, résumé rendering and replay were untested because the official availability gate did not clear.
- Quota: 98% weekly at start and 98% on fresh read at 22:41:25 UTC. No shorter window was reported. The controller's 22:41:21 UTC sample was also 98% with its Medium gate.
- Next admissible card: A1 for Myticas Consulting `linkedin:4499613889`, subject to the controller's fresh quota and one-lane gates. The save file identifies a Toronto on-site role and includes 36069 in the title. The client and official requisition identity still need independent verification. Card B remains held, and the Zoho fallback is premature while ranked saved candidates remain.
- Git: both the night branch and the normal job-search checkout were clean after the checkpoint. The note and shortlist are Git-ignored. No project-code changes, commit or push.

## Checkpoint 2

- 2026-12-10T17:42:34-05:00 — Started the reviewed Myticas Consulting card under Night. Controller gate: 98% weekly, Medium. Both job-search checkouts were clean.

- 2026-12-10T17:43:38-05:00 — Held Myticas recruiter requisition 36069 after 76 seconds. Careers and the candidate detail URL both returned HTTP 403. The indexed recruiter copy did not identify the hiring client. Preliminary API and integration-test evidence does not establish the copy's two-year professional experience or Toronto on-site requirement.
- Proof: checked both bounded official responses and recorded their status and response hashes in `artifacts/myticas-36069-official-checks.json`. Validated the source checksum, preserved the CSC disposition, and checked the new HOLD and queue pointer. No verified official detail or application link. Résumé and replay remain untested.
- Quota: 98% weekly at start and on fresh read at 22:43:12 UTC. No shorter window was reported.
- Next admissible card: A1 for Blue J `linkedin:4491591060` under a fresh controller gate. The saved alert is Toronto remote, Software Developer - Applied AI. Card B still depends on verified eligibility, and the saved queue still precedes the mailbox fallback. Both job-search checkouts remain clean. No commit or push.

- 2026-12-10T17:44:01-05:00 — The turn-end guard reported no live watcher. This sandbox could not see recorded host lock owner PID 2992735 and found no watcher PID. The last heartbeat was 17:42:19 Toronto time. Host ownership could not be verified within this turn's permissions. The Myticas HOLD stands. Blue J is still the next ranked card, pending the supervision policy in effect at that time.


## Blue J checkpoint

- 2026-12-10T18:09:55-05:00 — Rejected Blue J `linkedin:4491591060` after 58 seconds. The saved company, exact title and Toronto-remote location matched the unique indexed [Blue J ATS listing](https://jobs.gem.com/blue-j/am9icG9zdDpck1ybKMakYW6HwhDLlyN_) for R166. Its requirements specify eight or more years of software development and at least two years of TypeScript. Index evidence establishes the scope mismatch, while live availability was left untested. No form was opened and no résumé was started.
- Proof: verified the original 45-lead checksum, preserved both prior HOLDs, and validated the new rejection and queue advance in `artifacts/shortlist.json`. The authorized branch stayed clean. There was no commit or push.
- Quota: 98% weekly at controller start and 98% on a fresh read at 23:09:27 UTC. No shorter window was reported. Both scoped host-controller smoke checkpoints passed before this turn.
- Next eligible card: Carbonhound `linkedin:4497563444`, Back-end Javascript Developer, Toronto on-site. Verify its official requisition and mandatory requirements under the next controller gate. The résumé card remains gated; ranked saved leads remain before the mailbox fallback.


## Carbonhound checkpoint

- 2026-12-10T18:11:44-05:00 — Verified Carbonhound Breezy requisition `b42d5d1170bf` after 70 seconds. The exact title matched the Toronto alert. The official board and detail both returned HTTP 200. The detail specified four days in downtown Toronto and Fridays remote. The application link was copied from the detail without opening it.
- Disposition: HOLD. The required office schedule is unconfirmed. Approved evidence supports HTTP backend and PostgreSQL work. The bank does not establish the preferred record of independently owning multiple production features. Résumé and replay remain gated.
- Proof: `artifacts/carbonhound--b42d5d1170bf/source-review.json` and its hashed normalized official description. Verified the unchanged 45-lead checksum, two recorded official responses, description hash, preserved prior dispositions and resulting queue pointer. The authorized branch stayed clean. No commit or push.
- Quota: 98% weekly at start and at 23:11:11 UTC. No shorter window was reported.
- Next eligible card: Push Operations `linkedin:4500607030`, Full Stack Software Engineer - Platform, Toronto remote, subject to the next controller gate. Proceed through the saved shortlist before considering fallback.


## Push Operations checkpoint

- 2026-12-10T18:13:17-05:00 — Rejected Push Operations `linkedin:4500607030` after 66 seconds. Its careers list linked the exact title to official position `position-a7_67a`. Both official responses returned HTTP 200. The role detail and indexed saved alert both specify five or more years of professional web development. The official detail calls the role Intermediate and specifies Pacific Time Zone for remote work. No form or résumé was opened.
- Proof: `artifacts/push-operations--position-a7_67a/source-review.json` binds the captured official description and records the alert's location discrepancy. The saved 45-lead checksum, prior dispositions, rejection and queue pointer were verified. The authorized branch stayed clean. No commit or push.
- Quota: 98% weekly at controller start and on fresh read at 23:12:44 UTC. No shorter window was reported.
- Next eligible card: Branch `linkedin:4499851961`, Product Builder, Toronto remote. Verify the exact employer and whether the job is in junior software scope under the next controller gate. The résumé remains gated.


## Branch checkpoint

- 2026-12-10T18:15:02-05:00 — Rejected Branch `linkedin:4499851961` after 75 seconds. Branch Furniture's Rippling board linked the sole Toronto Product Builder position. Board and detail returned HTTP 200. The role is approximately two-thirds product management and asks for 3–6+ years of combined product and software experience, prior roadmap ownership and Shopify Plus knowledge. No live form was opened and no résumé was started.
- Proof: `artifacts/branch--b42bdb21-70ef-44a4-b7cd-8d53578ffaee/source-review.json` binds the official description hash. Verified the unchanged 45-lead checksum, source hash and all six ranked dispositions. The authorized branch stayed clean. No commit or push.
- Quota: 98% weekly at controller start and on fresh read at 23:14:28 UTC. No shorter window was reported.
- Next eligible card: preflight the one authorized Zoho fallback after a fresh controller gate. Use only a verified local read-only credential route, the reviewed 20-alert and 30-day limits, and no tracking links. This checkpoint made no mailbox request. If that route is unavailable, proceed to C's independent deterministic identity and replay verification. Card B awaits a verified eligible lead.


## Bounded Zoho fallback checkpoint

- 2026-12-10T18:16:31-05:00 — Ran the one authorized 30-day fallback after verifying the local OAuth file's owner, permissions, required fields and official endpoints. Both searches returned ten rows. The pilot confirmed ten LinkedIn and seven Indeed alerts. It decoded the first Indeed HTML original, found zero supported posting IDs, and exited 1 at its guard. Exactly one original was read. No further originals, tracking links or application forms were requested.
- Proof: `artifacts/zoho-fallback-receipt.json` records the sanitized counts, stop condition and hashes of the unchanged copied scripts. The pilot left only those two scripts in its fallback directory. It retained no raw originals and produced no lead file. Verified the unchanged 45-lead checksum and all six existing dispositions.
- Quota: 98% weekly at controller start and on fresh read at 23:16:04 UTC. No shorter window was reported. Elapsed: 66 seconds.
- Next eligible card: C, deterministic identity and replay through the existing forwarded-intake and review seams. They are present in the authorized checkout. Use synthetic aliases, distinct requisitions and unresolved identities. A code change requires reproducing duplicate actionable work for one verified ATS ID. The résumé card remains gated and the fallback allowance has been used. The authorized branch stayed clean with no commit or push.


## Deterministic identity and replay checkpoint

- 2026-12-10T18:20:04-05:00 — Reproduced duplicate actionable items with synthetic alerts and verified the fix after 182 seconds. The forwarded-intake report now derives one action per verified canonical employer ID and retains both provider observations and counts. Same-title distinct requisitions stayed separate, conflicting and missing identities stayed held, and legacy replay rebuilt the worklist. No live employer or application workflow was tested.
- Proof: the defining CLI test failed 2 versus 1 before the change and passed afterward. The full suite passed 21 tests with zero failures and two expected companion collector/renderer skips. A separate CLI run reported one action for `greenhouse:exampleorbit:90001` with both aliases. Replay added zero and produced the same report hash. `git diff --check` passed. Private evidence: `artifacts/card-c-receipt.json`, `artifacts/card-c-cli/` and `artifacts/card-c-worklist.patch`.
- Quota: 98% weekly at start and at 23:19:09 UTC. No shorter window was reported.
- Next admissible step: D delivery review once this exact night checkout's Git metadata is writable through an authorized route. The Git mount is read-only; no staging, commit or push was attempted. Suggested subject: `fix: deduplicate forwarded review actions`. A supplied eligible role is still required for a real résumé or measured preparation comparison. All six ranked leads were decided and the single fallback was used.

## Workarounds
- The authorized Zoho pilot stopped at its first-original guard. Kept that stop in place and advanced to independent offline verification.
- Stopped Myticas lookups after two HTTP 403 responses. Used the indexed recruiter copy only to document uncertainties and advance to the independent Blue J card.
- Checked the employer careers page after the exact ATS detail returned HTTP 404. Retained the HOLD and moved the shortlist pointer forward. No authenticated fallback or application-form request was needed.

## Decisions I made for you
- Kept the role on HOLD because freshly retrieved official evidence did not confirm availability.
- Deferred the résumé and replay to a verified eligible lead and kept the next checkpoint on the ranked shortlist.

## Manual actions for morning
- [x] **M2 — Review and land the verified worklist change** — resolved. Charlie recorded delivery through PR #19. This checkpoint matched the preserved patch to the clean checkout's committed diff.
  - **Why / evidence:** `.git` is mounted read-only. The verified patch and test receipt are under `artifacts/`.
  - **Do by hand:** Review the working-tree diff on `night/2026-12-10-job-alert-value` through an authorized Git writer. Stage only the six tracked files in the patch and commit with the suggested subject. Push only the approved Night branch under existing remote authority.
  - **Done when / resume:** The verified worklist change has a local commit and any authorized push receipt. The broader-fleet action M1 remains outside this run's scope.

## Questions for morning
None.

## Charlie delivery and continuation

D delivery for the completed identity card is no longer held. Charlie
independently ran 21 passing tests (two companion skips), passed the privacy
gate, committed, pushed and opened job-search PR #19 for the duplicate
review-action fix. That commit is already in the clean Night checkout.
The next independent step is the early-finish reserve in the Night plan:
look for fresh suitable roles on official employer/ATS sites, then verify
and prepare a private packet if eligible. Do not repeat completed cards.
The prior Git-write blocker is resolved for this change. No user action.

## Public-source refill pass 1

- 2026-12-10T18:27:02-05:00 — Reviewed three Toronto roles in 219 seconds. Identity Digital ClearCompany `e2007734-a12a-ac58-b89e-f705b0b20f1b` was listed and its matching official detail returned HTTP 200. The role accepts zero years of relevant experience. Approved endpoint and PostgreSQL examples support fit. Held for unverified transportation/on-call and work-authorization facts. Copied the official application href without visiting it.
- DoorDash `3538391` returned 403 on the employer detail. Capital One `R247320` returned a Workday shell and 403 on the posting data request. Both stay held. Indexed graduation windows remain leads rather than fresh availability evidence. No further mailbox access.
- Proof: `artifacts/public-refill-pass-01.json`, official capture statuses and hashes, and the hashed Identity Digital source review. The prior code patch remains preserved. Its stable patch ID matches Charlie's commit `b04e0daed0fba69dd05021b5fb60170eff8d75be` in the clean Night checkout. No code or Git changes this checkpoint.
- Quota: 98% weekly at start and on the fresh 23:26:20 UTC sample. No shorter window was reported.
- Next eligible card: check authorized applicant evidence for Identity Digital's eligibility gaps. If those facts cannot clear the hold, use a distinct public-source refill for junior roles without a narrow recent-graduate window. Prepare a résumé only after eligibility is established.

## Identity Digital eligibility checkpoint

- 2026-12-10T18:28:30-05:00 — Kept Identity Digital `e2007734-a12a-ac58-b89e-f705b0b20f1b` on HOLD after 73 seconds. Reviewed the approved bullet bank, coverage notes and evidence JSON against the official posting. The two approved technical claims stand. Approved evidence did not establish transportation, on-call availability or work-authorization facts. The posting makes sponsorship case-by-case. No résumé was prepared.
- Refill continuation: PheedLoop's official careers page returned HTTP 200 and linked its Toronto entry-level software role to Collage `49014`. Its detail and candidate requirements are the next verification card. The application form was left unopened. No mailbox access.
- Proof: `artifacts/identity-digital-eligibility.json` binds the reviewed evidence hashes and the employer careers response. Weekly quota was 98% at start and at 23:27:32 UTC, with no shorter window reported. The delivered patch remains preserved and the authorized branch stayed clean.

## Private reply to Charlie — PheedLoop checkpoint

- 2026-12-10T18:32:48-05:00 — **Review first: PheedLoop Software Engineer – Entry Level**, Toronto, Collage `49014`. The employer-linked detail returned HTTP 200 twice, confirmed an existing vacancy, and showed no graduation-year cutoff. The 2024 degree fits the posted education requirement. The approved Triway endpoint and NT Charts React examples map to distinct responsibilities. Python/FastAPI and SQL are supported. Django and work authorization are not claimed.
- **First action, taken:** created and replayed the [private review packet](artifacts/pheedloop--49014/packet.json). It includes the [one-page résumé](artifacts/pheedloop--49014/resume.pdf), [inspected 200-DPI preview](artifacts/pheedloop--49014/resume-preview.png), copied official application href and bound claim map. Final Letter PDF has selectable text, no overfull boxes, and 35.77 pt bottom whitespace within the 21.79–51.72 pt bound. The [replay receipt](artifacts/pheedloop-49014-replay.json) confirmed the same official source hash, the same packet path and hashes, and zero additions in 0.235 seconds. No application form was requested.
- **Second independent action, queued:** verify Prolucid Junior Software Engineer/Developer, Mississauga, Workable `DBA98070BB`. Its indexed employer detail says 0–3 years and names southern Ontario client travel and Canadian work eligibility. Keep it held if those facts cannot be established and switch to another official source. The indexed posting is a lead until live verification.
- **Filter tally:** the six saved reviews yielded 3 scope rejections and 3 holds. The first public refill added 3 holds, including Identity Digital's unverified role-specific eligibility. PheedLoop is the first private review-ready packet. No other role is in the decision queue. Weekly quota remained 98% at the cutoff for this checkpoint. Elapsed: 233 seconds. No mailbox, code or Git changes.

## Private reply to Charlie — Prolucid checkpoint

- 2026-12-10T18:35:04-05:00 — **Prolucid HOLD.** The exact Workable detail and public posting data returned HTTP 200 and showed published requisition `DBA98070BB`, Mississauga, 0–3 years. The approved bank supports implementation and testing. The must-have Canadian work eligibility and client-site travel were not established. No résumé or form was opened. PheedLoop remains the only review-ready role. This pass added one hold and zero scope rejections.
- **Recommend first: verify WELLSTAR DoctorCare/ClinicAid**, a remote-Canada junior role. Concrete evidence is the [live employer careers list](https://wellhealthtechnologiescorp.applytojob.com/), preserved in `artifacts/wellstar-doctorcare-board-check.json`. It links distinct ID `5kq5CE1n76`. The earlier PatientSERV ID `URnVV0S4yQ` stays excluded. The listed responsibilities point to Python/TypeScript APIs and SQL, a stronger technical match. This turn verified the board link without opening the possible combined application page. Next use employer-published detail-only evidence if available.
- **Independent alternative: Agility PR Solutions**, Rippling `c8659284-b825-4008-8ddb-8b98d6368989`. The indexed description says fully remote while the location label says Ottawa. Confirm remote applicability and whether Kafka/Maven are gating before any résumé.
- Proof: `artifacts/prolucid--DBA98070BB/source-review.json` binds the normalized official description and approved evidence checks. Weekly quota was 98% at start and at 23:34:18 UTC, with no shorter window reported. Elapsed: 134 seconds. No mailbox, code or Git changes. The delivered patch remains preserved.

## Private reply to Charlie — second public-source refill

- 2026-12-10T18:37:25-05:00 — **WELLSTAR DoctorCare stayed held.** The employer board confirms distinct `5kq5CE1n76`; indexed responsibilities are a match, but no verified description-only endpoint was found. The combined JazzHR route was left unopened. The archived PatientSERV role stayed excluded.
- **Agility PR stayed held.** Its exact Rippling board and junior detail both returned HTTP 200. The description says fully remote while its label is Ottawa. Kafka and Maven are listed experience. The approved bank supports data integration but does not establish those tools or remote eligibility.
- **Harbor advanced.** Its public Greenhouse posting data returned HTTP 200 for `5238900007`, Junior Developer (Finance Systems), remote Canada, 0–2 years. It welcomes internships and projects and sets no narrow graduation cutoff. Independent approved REST and PostgreSQL evidence map to its responsibilities. C#/.NET and Elite 3E remain gaps. Travel is conditional and unconfirmed.
- **Recommend first: make the private Harbor packet** from the [exact source review](artifacts/harbor--5238900007/source-review.json). Starting from source verification this turn, the next authorized step is binding and replaying the one-page output. **Independent second action:** refill from a distinct public employer for a 2024-compatible junior role if Harbor hits a hard gate. PheedLoop remains first in the review-ready queue.
- **Filter tally:** three screened, two holds, one packet candidate, no new scope rejection. [Refill proof](artifacts/public-refill-pass-02.json). Weekly quota remained 98% through 23:36:35 UTC, with no shorter window reported. Elapsed: 131 seconds. No live forms, mailbox access, project changes or publication. The delivered patch remains preserved.

## Private reply to Charlie — Harbor checkpoint

- 2026-12-10T18:40:13-05:00 — **Two private packets are ready for review.** [PheedLoop](artifacts/pheedloop--49014/packet.json) remains first for exact REST/React alignment. [Harbor Junior Developer (Finance Systems)](artifacts/harbor--5238900007/packet.json), remote Canada, is second. Its 0–2 year posting welcomes internships and has no narrow graduation cutoff. REST endpoint and SQL integrity claims come from separate approved projects. C#/.NET and Elite 3E are not claimed. Occasional travel remains conditional.
- **Action taken:** built [Harbor's one-page résumé](artifacts/harbor--5238900007/resume.pdf), inspected its [200-DPI preview](artifacts/harbor--5238900007/resume-preview.png), and validated Letter size, selectable text, and 35.77 pt bottom whitespace within the approved 21.79–51.72 pt range. The official posting is the application destination. A separate direct form href was unavailable from the description-only feed, and no live form was opened. [Replay](artifacts/harbor-5238900007-replay.json) rechecked the live official description and all bindings in 0.173 seconds, reused the same path and added zero files. Preparation from TeX generation to bound packet took 29 seconds. No comparative savings were measured.
- **Recommend first next:** verify Analyticsmart Jr. Full Stack Developer `9b968983-2c3e-42eb-aa00-db788cdb0d21`. The [employer board](https://analyticsmart.com/careers/) returned HTTP 200 and linked the exact published ATS route. The skill overlap is Node/React/APIs and the 1–2 year requirement needs exact validation. **Independent backup:** verify its distinct Jr. Back End Developer `f042bf7e-b845-4be5-8842-58a5d7ce4f00` against the same gates. The older same-title ATS result is a different ID. If both share an unmet gate, move to a distinct employer.
- **Filter and budget:** Harbor advanced from the second refill's packet candidate to private review-ready. The new employer-board check added two candidates for future verification, no rejection and no additional packet. Weekly quota remained 98% through 23:39:08 UTC. Elapsed checkpoint: 157 seconds. No application, contact, mailbox, publication, or tracked change.

## Private reply to Charlie — third public-source refill

- 2026-12-10T18:42:57-05:00 — **Three holds, zero new packets.** Both employer-linked Analyticsmart exact detail URLs returned HTTP 404. Veeva’s Toronto Associate Software Engineer in Test `fecaef42-b5c1-4fb2-b819-058171174ed1` returned HTTP 200 and fits early-career testing. Its overall GPA and first-two-years office cadence gates remain unconfirmed. The approved CS GPA cannot stand in for overall GPA. Brim’s public careers page did not identify the exact junior role and the indexed copies disagree on freshness.
- **Recommend first: consolidate the private decision queue.** [PheedLoop](artifacts/pheedloop--49014/packet.json) and [Harbor](artifacts/harbor--5238900007/packet.json) are already review-ready and have replay receipts. The next bounded card will recheck the exact official sources and hashes and put both in one ranked view with their concrete gaps. **Independent alternative:** check a distinct, genuinely junior official posting only when its title, region and initial requirements suggest a better fit. This turn already pivoted to a different employer and ATS after the two Analyticsmart 404s.
- [Refill proof](artifacts/public-refill-pass-03.json) captures exact IDs, dispositions and response hashes. Weekly quota was 98% at start and at 23:42:19 UTC. No shorter window was reported. Elapsed: 131 seconds. No mailbox, live form, publication, or tracked change. The delivered patch remains preserved.

## Private reply to Charlie — decision queue and closeout

- 2026-12-10T18:45:09-05:00 — [Private decision queue](PRIVATE_REVIEW_QUEUE.md) ranks PheedLoop first and Harbor second with exact links and fit, plus role-specific review gaps. Both official source checks returned 200 with unchanged normalized descriptions. Rechecked 14 artifact hashes and 24 claim bindings. Both PDFs are single-page Letter. Each earlier replay reused its packet with zero additions. The recheck used posting descriptions and left both forms unopened.
- The first recheck compared an unresolved relative application href as an absolute string. Its separate source check confirmed unchanged posting text. PheedLoop’s application href is the copied link from its earlier verified packet. Harbor’s application destination was confirmed via official Greenhouse posting data.
- Final independent search produced only previous candidates, graduation-window restrictions, student internships, or unverified exact leads. Three recorded refill passes precede the closeout. No further authorized card has a concrete eligible requisition. A fresh exact posting or new approved eligibility evidence can reopen a named hold.
- Weekly quota was 98% at the fresh handoff check at 23:44:16 UTC. Elapsed checkpoint: 120 seconds. The reviewed code change remains delivered at `b04e0daed0fba69dd05021b5fb60170eff8d75be` and its diff is preserved. No application, newer code change, or publication was made here. Host controller owns the run cutoff.

## 2026-12-10 18:56 Toronto | Reopened checkpoint 1 | Historical LinkedIn sample

The owner’s appended scope and Charlie’s reviewed one-attempt pilot controlled this card. Ran `python3 -B pilot.py` once from `artifacts/zoho-historical-resume/` with no existing claim or result. Exit 0 in 8.140 seconds. Zoho returned 10 eligible LinkedIn search rows. The pilot read exactly 10 LinkedIn originals, recorded three valid zero-ID skips, and derived 45 unique LinkedIn posting IDs from 136 parser matches. No Indeed originals, posting links, or application routes were fetched. All 45 leads remain unverified. The claim closes the mail lane. No retry or additional mail read.

Proof is in `artifacts/zoho-historical-resume/{attempt.claim,summary.json,posting-leads.json}`. Read-back assertions passed for private file permissions, LinkedIn-only numeric identifiers, count agreement, the ten-original cap, zero-ID skips and zero links opened. The authorized branch was clean and the latest controller sample was 98% weekly.

Charlie, the sample is now available for an offline exact-ID join. The next two independent actions are (1) merge and screen the saved and new lead sets by exact LinkedIn ID, preserving previous dispositions and recording counts plus a cursor, and (2) reproduce the relative-vs-absolute apply-link discrepancy with synthetic same-origin, invalid, and off-origin inputs. I recommend the lead triage first. Its proof is a count of overlapping, new and previously reviewed IDs before checking any exact employer page. Screen the saved McKesson `linkedin:4500258854` lead once if still eligible by title and unreviewed. If no packet qualifies, take the offline link-check card with no tracked patch unless a repo-owned path reproduces the gap.

Next eligible card is saved-lead triage. NEXT.

## 2026-12-10 18:59 Toronto | Reopened checkpoint 2 | Saved-lead triage

The historical sample added zero exact LinkedIn IDs. All 45 matched the saved set with no field conflicts. Screened the 45 unique rows once. Preserved six previous decisions and the two already prepared roles, dropped 13 explicit above-junior titles, deprioritized 17 with no junior signal, screened three out on indexed experience requirements, and retained four named holds. The input hashes, per-ID reasons and completed cursor are in [the private triage receipt](artifacts/historical-saved-lead-triage.json). Python assertions and a JSON read-back passed. The authorized checkout stayed clean. The controller sampled 97% weekly at the start and again at 23:58:39 UTC.

McKesson remains on HOLD. Two matching official description pages confirm distinct JR0157778 and JR0157779 openings in Mississauga. Both accept 0–2 years and relevant project experience. The alert gives no requisition, and the approved bank supports APIs and testing but does not establish the required enterprise low-code foundation. The other holds are Crewlia New Grad (actual hiring employer and Canada/2024 eligibility), Simplii React (exact employer level unverified), and Knotch Front End (exact employer level unverified). No third packet was eligible. CSC Generation, Myticas and Blue J were carried forward without new requests. No mail, forms or applications were opened.

Charlie, take the offline href check first. Reproduce the false discrepancy with a relative official href versus its absolute equivalent, and verify that invalid or off-origin candidates remain held. Pin the responsible code path before editing. An independent second action is to verify a distinct employer posting when there is fresh exact evidence of a credible junior fit, without reopening the four holds on unchanged evidence. PheedLoop and Harbor remain the review queue.

## Reopened checkpoint 3 | Offline application href check

Reproduced the relative-versus-absolute false hold in the private queue comparison. The tracked queue reads a different schema and its packet preparation gate deliberately requires the canonical absolute href from Lever's posting JSON (`src/reviewed-fit.mjs`). The two private Collage and Greenhouse packets and their earlier recheck do not use that path. No tracked code or Git change was made.

The [private checker](artifacts/private-link-check/check.mjs) now resolves hrefs against the official detail URL before comparison. Missing, malformed, credential-bearing, off-origin and different-destination inputs stay on HOLD. The [fixture test](artifacts/private-link-check/check.test.mjs) reproduced three failures with the raw comparison, including both relative-link cases. All 15 passed after the change. Direct CLI checks returned `match` for an equivalent relative href and `hold` with exit 1 for an off-origin href. [Offline replay](artifacts/private-link-check/offline-replay.json) matched the earlier PheedLoop capture and the Harbor employer posting destination. The most recent PheedLoop recheck stored a null destination, so that receipt alone still cannot verify its current href. The packet and the original receipts were preserved. No network requests were made.

Charlie, next verify PheedLoop’s current href by fetching only its official job description, copying the href without visiting its target, and checking it with the new comparator. Record the raw href, status and description hash so a fresh review distinguishes missing evidence from a changed destination. An independent alternative is one distinct official-employer refill if a concrete early-career posting surfaces. The mail lane is closed, the saved-alert triage cursor is complete, and the existing review queue is still PheedLoop then Harbor. NEXT.

Controller samples were 97% weekly at 23:59:31 and 00:00:17 UTC. The checkout was clean and the bounded checkpoint took about one minute.

## Reopened checkpoint 4 | PheedLoop exact destination verified

At 19:01 Toronto, the official Collage detail for PheedLoop `49014` returned HTTP 200. Its two Apply Now anchors agreed on a single root-relative href, `/jobs/pheedloop/49014/apply`. The hardened offline comparator resolved it to the packet’s saved absolute link and returned `match`. The normalized description matched byte for byte and the saved packet hash matched the prior queue receipt. The [new receipt](artifacts/private-link-check/pheedloop-live-recheck.json) binds the raw response hash, description hash and copied href. Only the description was requested. PheedLoop stays first, followed by Harbor with its official posting as the existing verified destination.

Charlie, the refill found an indexed PolicyMe junior lead, but its current [official Lever board](https://jobs.lever.co/policyme) returned HTTP 200 without an exact junior description link. The [board receipt](artifacts/private-link-check/policyme-refill-lead.json) records that result. The search also surfaced a student-only Sun Life role and already reviewed results. Next, resolve the distinct Genesys Associate Software Developer (Toronto Flexible) to an official requisition and verify the indexed 0–2 year requirement, location and two independent approved claims. The [indexed lead](https://nextraise.ai/jobs/associate-software-developer-at-genesys-4d99d920549a) is discovery evidence only. If no exact description is available, independently check the employer route for Wonderbrands Fullstack Software Developer (Open to New Grads), Toronto/Etobicoke, and confirm 2024 eligibility and whether the .NET stack is mandatory. No packet for an unverified source. NEXT.

Both receipt read-backs passed. Weekly quota held at 97% through 00:01:55 UTC. The mail lane stayed closed, the application target stayed unopened, and the authorized branch stayed clean.

## Reopened checkpoint 5 | Distinct employer refill

At 19:04 Toronto, completed a two-candidate refill after the PolicyMe board showed no exact junior role. [Refill receipt](artifacts/public-refill-pass-05/receipt.json) recorded two holds and zero new packets. The authorized branch stayed clean and the controller sampled 97% weekly at 00:02:47 and 00:03:33 UTC.

- **Genesys Associate Software Developer, Toronto.** The company careers page linked its official Workday board. The public job search returned HTTP 429 and was left there. The December listing and its 0–2 year requirements remain indexed leads with no confirmed current employer requisition. [Employer careers](https://www.genesys.com/company/careers)
- **Wonderbrands Fullstack Software Developer (Open to New Graduates) – Hybrid, Etobicoke.** The employer-linked Vizi detail for exact ID `420857` returned 200 and identified an existing vacancy. The posting targets recent graduates and gives no numerical graduation cutoff. It gives C#/.NET as an example and prefers SQL Server/T-SQL. Independent FastAPI and typed React claims support fit, with additional PostgreSQL evidence. The approved evidence did not establish the full required stored-procedure and query-optimization skills. No separate apply href appeared in the description response. Held before résumé preparation. [Official description](https://vizi.vizirecruiter.com/Wonderbrands-4624/420857/index.html)

Charlie, next reconcile the private decision queue with the reopened receipts. Its summary still ends at the earlier fallback and omits the exact historical join and the fresh PheedLoop href verification. Keep both role packets intact, recheck their local bindings and update the brief with the new evidence and the named holds. The independent second lane is a new exact employer requisition or changed eligibility evidence. None of this pass's cases qualifies for another immediate lookup or a third packet. No mail, live forms, employer contact, publication or repo changes this card. NEXT.

## Reopened checkpoint 6 | Private handoff complete

At 19:05 Toronto, updated the [private decision queue](PRIVATE_REVIEW_QUEUE.md) from the reopened receipts. PheedLoop remains first with its official copied application href verified at 19:01. Harbor remains second with its official posting as the verified destination from 18:43. Both official checks are within the 24-hour freshness window. The [offline verification](artifacts/private-queue-reopened-recheck.json) matched both packet hashes, 14 artifact hashes and 24 claim bindings directly against the approved bank. Both PDFs contain selectable text and are one US Letter page. Both prior replay receipts showed zero additions. Verified all local links and both ranked rows in the updated handoff. No network was used this checkpoint. The controller sampled 97% weekly throughout the checkpoint and the authorized branch was clean.

Charlie, no distinct useful authorized card remains on the present evidence. The one-attempt mailbox lane closed after 10 LinkedIn originals. Its 45 exact matches added zero new leads and the 45-ID saved cursor is complete. Three original public refills and the reopened PolicyMe, Genesys and Wonderbrands pass are recorded. The reopened pass yielded no eligible third packet. The published branch deduplication patch remains host-delivered and preserved locally. The separate private href bug reproduced offline, passed 15 tests after correction and was verified against PheedLoop's live description without opening the form. No unresolved tracked defect was demonstrated.

The next eligible card is conditional on fresh exact employer evidence for a genuinely junior role or new approved evidence that clears a named hold. If the existing packets are used after their 24-hour window, first recheck the two description sources and the copied destination. No immediate repeat of an exhausted source, mailbox access, application, contact or publication. DONE.

## Continuity checkpoint 1 | Mechanical Orchard exact-source review

Verified Charlie’s captured Lever payload against the plan SHA-256 and exact requisition `3ee619b5-9916-453c-8ed0-30fcbf75a675`. The role is full-time remote Canada, has no numerical graduation cutoff, and lists 1–4 years through internships or similar experience as preferred. Three independent approved claims cover regression fixtures, applied AI retrieval, and checkpointed data ingestion. The [source review](artifacts/mechanical-orchard--3ee619b5/source-review.json) binds the description and claim evidence and preserves the copied application href. The default pair-programming work style is an explicit basic qualification. Comfort with it remains unconfirmed, so I recorded HOLD before résumé preparation. This checkpoint used the existing source capture offline. No application route or mail was accessed. Receipt read-back passed, the checkout was clean and the controller showed 97% weekly.

Next eligible card: compare this verified hold with PheedLoop and Harbor in the private decision queue and verify the new source-review and claim bindings on replay. Keep résumé preparation conditional on approved role-specific evidence clearing the basic qualification. Loblaw remains closed for this run. NEXT.

## Continuity checkpoint 2 | Verified reserve and handoff

Added Mechanical Orchard as a verified reserve in the [private decision queue](PRIVATE_REVIEW_QUEUE.md). PheedLoop remains first and Harbor second. The [offline replay](artifacts/mechanical-orchard--3ee619b5/offline-replay.json) revalidated the exact captured posting, copied but unopened href, normalized description hash, three independent approved claim bindings and both ready packet hashes. Receipt read-back and Git diff checks passed. No résumé, network request or tracked change this checkpoint. The controller sampled 97% weekly.

The continuity refill reviewed Mechanical Orchard against exact source evidence and carried forward the existing Loblaw 404. Neither produced an eligible third packet on current evidence. The original public refills and reopened PolicyMe, Genesys and Wonderbrands pass remain recorded. The next eligible card is a Mechanical Orchard packet if approved evidence clears its basic pair-programming qualification, or a distinct junior role with fresh exact employer evidence. The saved-lead and mailbox lanes are exhausted and the private link fix is verified. No independent card is currently actionable. DONE.

## 19:28 Toronto | Staged controller queue repair complete

Implementation-only checkpoint. The [staged patch](controller-queue-work/controller-queue.patch) has SHA-256 `c2963eb6fa78a2c04449e30a904cbe08d911f915f3f490e261e6ba4d0c7798e5`. It applied to an isolated copy of the original controller and regression tests and reproduced all six staged deliverables byte for byte. The job checkout is clean. No live controller, watcher, hook, service, task record or unrelated session was changed. No network or mailbox work occurred.

Queue-mode dispatch is finite and pinned to a reviewed manifest. The host claims before dispatch, binds the returned turn ID in trusted state, then atomically publishes a private per-claim handoff. The worker copies the binding into a separate proof receipt. The host validates proof against trusted state and consumes it once. The handoff has no authority. Incomplete or missing proof pauses the queue. A valid card DONE advances to the next approved card. Exhaustion has a distinct reason.

Verified six [legacy regressions](controller-queue-work/queue-legacy-tests.txt) and twelve [queue checks](controller-queue-work/queue-tests.txt). The fake worker read the host-published exact binding, completed a dry A, advanced through B and C with no duplicate starts, and reached exhaustion. Stale or foreign identity, missing evidence, manifest drift and fresh quota/clock denials were covered. The independent cutoff test reloaded trusted ownership after simulated service loss, ignored both a foreign active turn and forged writable ownership records, and interrupted only the bound turn. Missing or unknown ownership latched the queue without interrupting. The controller sampled 97% weekly near close of this roughly five-minute checkpoint.

Next eligible action belongs to Charlie: review the [staged migration and limitations](controller-queue-work/README.md), including independent verification of host transport, writable roots and both queue-specific cutoff entries before any installation. The legacy timers do not protect queue-owned turns. A crash before the transport ID can be persisted pauses the run for exact host reconciliation. The prior public-source refills remain recorded. This legacy turn ends here, with the implementation staged and no launch requested.
