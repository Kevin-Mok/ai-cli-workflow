# LinkedIn-source Night executor report

Local checkpoint is implemented and verified; full LinkedIn/real-person/publication acceptance remains paused for owner action. No new provider work is running.

## Delivery

- Branch: night/2026-11-12-linkedin-sources
- Commit: 02291256f712cf5fc3c70032d9e4976b12607104 — feat: add gated local employer job intake
- Exact tree: 07549a30f6f9ec9faf84c1ba284b8f021201943d
- Worktree tracked-clean after commit; ignored NIGHT_NOTE.md remains local. No unrelated pre-existing work existed or was bundled.
- No push/PR/merge/deployment/no-mistakes. Configured origin Kevin-Mok/job-search-ops id1180208719 is private=false; owner002/003/005/006 directs no public push. Local commit is preserved.
- Actual runtime selection: current thread turn_context gpt-6.1-sol/medium, no children/delegation.

## Observed proof

- Final build: pnpm build, exit0, verified-build.log.
- Focused: pnpm exec vitest run tests/employer-source.test.ts tests/employer-cli.test.ts tests/linkedin-route.test.ts tests/linkedin-public-review.test.ts tests/linkedin-transport.test.ts — exit0,77tests/5files, closure-focused.log.
- Full: CI=1 JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/firstmate/data/2026-11-12-linkedin-sources/renderer pnpm exec vitest run --maxWorkers=1 — exit0,981tests/40files, zero skips,78.51s, verified-full-suite.log. Earlier974/976/980 passes are historical. Serial local success does not fix/waive prior hosted-CI generated-module hypothesis. No hosted run for this branch.
- Actual permitted ATS smoke:6serial GETs, statuses200/200/404/200/200/200, >=15001ms after previous completion. Three current complete Toronto engineering postings; one separate canonical layout hold; no duplicate URL records. Whole description/list/additional sections match an independent HTMLParser for all3complete jobs. Original LinkedIn requests0 this task.
- Search and supplied local employer URL intake run in separate processes; stable repeats make no further HTTP, no duplicate posting. LinkedIn supplied URL/ID remains held and was not requested. All3current full descriptions have unknown publication date and hybrid/location needs_review. No last24h or real eligibility/fit/resume claim.
- Final synthetic capture/prepare/attach/verify all exit0; runtime-final-exits.json. Repeated capture retains2postings/versions[1,1]; proof2threads/2fit notes/2matching PDFs,0live LinkedIn/Discord/Gmail. Correct employer header, one-page CMU Letter612x792,55.465pt bottom whitespace. Both final preview file hashes equal a2665dd9966ad24f6aac0b43e75edf90f4400bd58d47558d844128b239ab144c, the exact shared raster visually inspected; final PDF hashes are in verified-demo-prepare.json. No real candidate used.
- Dry-run actual employer CLI exit0, requests0 and no DB created; final-dry-run.json. Diff and new-script syntax checks exit0.

## Failure evidence and alternatives

Known original saved LinkedIn session:2HTTP200 requests,10IDs,0descriptions/0dates, persistent cooldown; real trigger unknown without raw blocked page. No second failed-session receipt was found. Do not conflate two requests with two sessions or a synthetic classifier correction with real diagnosis.

Historical standalone artifacts were located and inspected read-only, never executed/imported: search10unique full-labelled saved bodies, minimum1892chars,11requests,10dates and15.225s minimum start interval; separate URL3bodies/3requests/0dates and16.335s interval. Receipts support historical success, not current reliability; standalone anonymous-cookie behavior is excluded. No original response HTML is available to prove the current failure cause.

Pinned JobSpy upstream68b88d6909a2342ad75fbb945c4204a3a7ed6665 (MIT), same LinkedIn guest endpoints and hidden cookie/network defaults: reviewed, not executed. Native Greenhouse/Lever protocol adapters avoid executing downloaded libraries and retain source provenance.

- https://github.com/speedyapply/JobSpy/tree/68b88d6909a2342ad75fbb945c4204a3a7ed6665
- https://docs.greenhouse.io/job-board
- https://github.com/lever/postings-api/tree/f61aac5831a193bc66e1183c3ad102739dfd9f56

Greenhouse's actual list/detail200 stopped on local custom-career-URL admission. Both responses/hold preserved; offline synthetic correction only. One obsolete Lever board token404 was cached; verified distinct boards were evaluated serially. Current successful source is Lever, not equivalent LinkedIn coverage. No source stop/cooldown was cleared.

## Privacy custody

Original base tree fd73a5674343c2270ece867a481691707840e337 passed unchanged exact-tree gate0/0. Initial candidate5edd1d962d37921f46875a92acccbdfeda989ab9 blocked on2unchanged public LinkedIn sender allowlist matches; exact values/path/line/context are in privacy-candidate-tree.json. Sanitizer dry run only, broad legacy proposal not applied. Owner006 supported narrow repair: admitted src/core/linkedin-route.ts restored byte-exact at efa7eb1a536bbe52cabc93a743aa6c43d282afca; target-bound canonical queue/claim and immediate transport checks block real employer sends after pending/thread-pending/uncertain restarts. No sender obfuscation, approval/policy/manifest/scanner/hooks changed. Final immutable tree and exact-index checks pass0/0 (privacy-final-tree/index.json). Full staged patch retained final-candidate.patch. No real job text/profile/PDF/Night note was committed.

## Artifacts and next actions

- Repo: plans/linkedin-source-night.md; docs/employer-sources.md; docs/handoffs/employer-sources.md; prompts/employer-source-review.md; docs/smoke-tests.md; both dated employer incidents.
- Private: employer-live/jobs.sqlite, body-verification.json, standalone-receipt-review.json, source summaries/repeat receipts, verified-synthetic-demo PDFs/previews/journal, runtime-final-* and privacy/memory receipts.
- NIGHT_NOTE.md holds8open actions: original LinkedIn clearance, second failure evidence, approved real profile, real eligibility/location review, private publication, Greenhouse stop review, parent-owned canonical learning registration, parked account delivery. M9 privacy admission is resolved. First practical step is approved private profile/evidence plus actual eligibility review while source/publication holds remain.
- Targeted canonical postmortem checks both exit1/new/unregistered. Parent owns registration/hashes/aliases/findings under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/; worker exact write scope forbids it. Exact finalized hashes/aliases are in memory-final-source-check.json and memory-final-privacy-check.json. No installed copy edited.

## Morning options

A recommended: use bounded employer-only route and review approved private profile/eligibility, keeping LinkedIn and publication held. B: Kevin explicitly reviews original cooldown and authorizes supported bounded LinkedIn capture with retained raw response. C: use manual full-description intake and existing approved-evidence pipeline without new source calls. No new accounts, sends, visibility change, bypass, automatic restart or source retries are authorized.
