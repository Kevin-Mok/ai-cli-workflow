## What Changed

- Add verified Gmail capture intake for LinkedIn alerts, canonical posting deduplication, and durable Discord alert/thread delivery with retries and reconciliation.
- Add versioned eligibility review, evidence-backed fit scoring, private resume preparation and rendering, and PDF attachment gated by visual approval of the exact hash; generate immutable Codex dispatch plans with execution blocked.
- Add authorized Discord review actions with replay protection, fixture demo tooling, regression coverage, and workflow documentation.


## Current layout and hosted CI evidence

The earlier sparse resume screenshots below are historical transport evidence, not the current layout acceptance proof. The current synthetic support/Python previews come from the successful [hosted CI run](https://github.com/Kevin-Mok/openclaw/actions/runs/43086912602) and its `synthetic-resume-proof-d817d89dcb5a76f5cb3027b5a8c33ec930f1e712` artifact.

- Hosted Node 22 tests and build passed: **286 tests across 26 files**, with mandatory PDF rendering. Support and Python postings select different approved synthetic claims; the long-text control, overflow rejection, visible bullet markers, fonts, links and geometry checks also pass.
- The layout restores the canonical page context: approximately **32.25–579.75pt** horizontal text bounds on one-page Letter, with local regular/bold CMU. Sparse content and legitimately held statements remain separate from geometry; no filler or page stretching is added.
- The CI source `d817d89dcb5a76f5cb3027b5a8c33ec930f1e712` and published follow-up merge `bbdbcebf75493932cff45cbae6e039978491ae08` have the identical tree `ddf81aa20729a7345ff7e389ce52d7083d497eb1`. At readback, the published follow-up head had two successful checks. This is evidence for the follow-up tree, not a claim that a later combined parent head has already passed CI.
- All public previews and fixtures are synthetic. Private candidate inputs, held claims, contacts and artifacts remain excluded; live accounts, workflow model dispatch and applications remain outside this delivery.

### Synthetic support preview from successful CI

![Hosted CI synthetic support resume](https://github.com/user-attachments/assets/ec621ee2-2fee-4fa1-a821-bc95940a3295)

### Synthetic Python preview from successful CI

![Hosted CI synthetic Python resume](https://github.com/user-attachments/assets/351045e3-f744-43ff-ac9f-0f9cf284fd18)

<details>
<summary>Exact hosted CI PDF and preview hashes</summary>

```text
Support PDF SHA-256: 6a2f9ecb630ef2f74bcb32dac26213336607c50137514e571952805f2839679d
Support PNG SHA-256: d7a6111a8d9539d0c0ce1417cb8f1571dd2aa00e0271b66be4c7741965607a45
Python PDF SHA-256: 5777c1d26b77544671cfe1d760ee9151f24294973e65b37601bb11e643b16af1
Python PNG SHA-256: b8eedc253220792ee5f9d5f6492b17069ff2b61b14bfbe1707d336460ae36f80
```

The supplied hosted CI PNGs were inspected and their bytes match the existing synthetic attachment hashes, so these public attachment URLs are reused.
</details>

## Delivery scope

The follow-up also adds mandatory hosted CI and preserves audited duplicate holds across posting refreshes. Existing explicit eligibility, immutable-input, exact-byte visual approval and delivery-reconciliation controls remain in place. The original workflow description is retained above; its prior testing and sparse screenshot section is retired below.

<details>
<summary>Historical original validation and sparse screenshots — superseded for current layout acceptance</summary>

## Risk Assessment

✅ Low: The offline workflow retains explicit admission, immutable-input and delivery-reconciliation controls, with no substantiated correctness, privacy or scope defects found.

## Testing

Build and focused regressions passed without skips. Live offline CLI checks rendered and visually verified both resumes, exercised approval/input guards, attached exact bytes and confirmed stable replay. Initial Node ABI setup and an overly strict timestamp assertion were corrected. No full suite, lint, production sends, model calls or applications ran.

- Live validation: ✅ go - 7 of 7 scenarios driven live against the product

| Scenario | Result | Live | Evidence |
| --- | --- | --- | --- |
| Ingest synthetic LinkedIn alerts and prepare only explicitly eligible jobs in their original fixture threads | ✅ pass | live | intake.json, connections.json, prepare.json |
| Render and visually inspect two complete canonical resumes with correct targets and embedded CMU fonts | ✅ pass | live | resume-1.png, resume-2.png, pdf-properties.log |
| Attempt attachment with a wrong PDF hash or without visual approval and observe rejection without journal changes | ✅ pass | live | attachment-guards.json |
| Approve inspected PDFs and attach matching bytes to each original fixture thread | ✅ pass | live | attach.json, replay-proof.json |
| Repeat all five demo phases in separate processes while preserving threads, receipts, PDF hashes and delivery journal | ✅ pass | live | replay-proof.json, replay-connections.json |
| Supply incomplete or changed paired inputs and observe rejection without overwriting saved inputs or delivery state | ✅ pass | live | paired-input-guards.json |
| Complete offline review and planning while execution stays blocked and applications remain manual | ✅ pass | live | connections.json, replay-connections.json, final-leads.json |

![Inspected support resume](https://github.com/user-attachments/assets/11c49f62-d6b9-4a5a-b93f-1b7dd49e5109)
![Inspected developer resume](https://github.com/user-attachments/assets/72883060-7cf6-4a3f-b95a-4f014d41be92)
<details>
<summary>Evidence: Exact-byte attachment and replay proof</summary>

```text
{
  "separateProcessPhases": [
    "intake",
    "connections",
    "prepare",
    "attach",
    "state"
  ],
  "journalSha256": "b6e19e8f03b80e3b58044f6911e1e933c383e4ff72e2ad03574bc50ba69ae3ed",
  "journalUnchanged": true,
  "stateStableExceptApprovalTimestamps": true,
  "inspectedPdfHashes": [
    "03f9292d8177fc892d801e1c74615ef81f35677c9cd272aad25a1fcca9a828f2",
    "752f70f64006502a0d62a4c015d47c4a13cbcb5c5e5c3aa7d82c9858fc9ea83d"
  ],
  "attachments": [
    {
      "messageId": "fixture-attachment-9f87b61c0591ee5fca0e0885",
      "attachmentId": "fixture-file-9f87b61c0591ee5fca0e0885",
      "threadId": "fixture-thread-fixture-message-9794b29d54adc8640a3a36e1",
      "filename": "resume-e9ffad36b5ba-03f9292d8177.pdf",
      "bytesLength": 33842,
      "sha256": "03f9292d8177fc892d801e1c74615ef81f35677c9cd272aad25a1fcca9a828f2"
    },
    {
      "messageId": "fixture-attachment-a1fc7d6eaf7369f7a07694dc",
      "attachmentId": "fixture-file-a1fc7d6eaf7369f7a07694dc",
      "threadId": "fixture-thread-fixture-message-3cad2e7ab7bf0c4c96cf554a",
      "filename": "resume-45989370b7f7-752f70f64006.pdf",
      "bytesLength": 34279,
      "sha256": "752f70f64006502a0d62a4c015d47c4a13cbcb5c5e5c3aa7d82c9858fc9ea83d"
    }
  ]
}
```
</details>
<details>
<summary>Evidence: Attachment approval guards</summary>

```text
{
  "wrong": {
    "exit": 1,
    "stdout": "",
    "stderr": "⏳ Validating and attaching exact resume bytes | elapsed 0s\n⚠️ Visual approval must name the exact pending PDF SHA-256.\n"
  },
  "missing": {
    "exit": 1,
    "stdout": "",
    "stderr": "⚠️ Inspect the exact pending PNG, then pass --approve-visual with its PDF --sha256.\n"
  },
  "journalUnchanged": true
}
```
</details>
<details>
<summary>Evidence: Paired-input rejection evidence</summary>

```text
{
  "missing": {
    "exit": 1,
    "error": "⚠️ --candidate and --evidence must be supplied together.\n"
  },
  "changed": {
    "exit": 1,
    "error": "⚠️ Paired inputs changed or differ from this run; preserve it and choose a new output directory.\n"
  },
  "snapshotsUnchanged": true
}
```
</details>
<details>
<summary>Evidence: PDF dimensions and embedded CMU fonts</summary>

```text
pdfinfo resume-1.pdf
Title:           Alex Example | Customer Support Specialist | brightdesk-customer-support-specialist-9fc5d12f9509
Creator:         Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/<IP_ADDRESS> Safari/537.36
Producer:        Skia/PDF m156
CreationDate:    Tue Nov 10 18:39:09 2026 EST
ModDate:         Tue Nov 10 18:39:09 2026 EST
Custom Metadata: no
Metadata Stream: no
Tagged:          yes
UserProperties:  no
Suspects:        no
Form:            none
JavaScript:      no
Pages:           1
Encrypted:       no
Page size:       612 x 792 pts (letter)
Page rot:        0
File size:       33842 bytes
Optimized:       no
PDF version:     1.4
pdffonts resume-1.pdf
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
AAAAAA+CMUSerif-Bold                 CID TrueType      Identity-H       yes yes yes      4  0
BAAAAA+CMUSerif-Roman                CID TrueType      Identity-H       yes yes yes      5  0
pdfinfo resume-2.pdf
Title:           Alex Example | Junior Python Developer | maple-systems-junior-python-developer-53ed0e597bde
Creator:         Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/<IP_ADDRESS> Safari/537.36
Producer:        Skia/PDF m156
CreationDate:    Tue Nov 10 18:39:10 2026 EST
ModDate:         Tue Nov 10 18:39:10 2026 EST
Custom Metadata: no
Metadata Stream: no
Tagged:          yes
UserProperties:  no
Suspects:        no
Form:            none
JavaScript:      no
Pages:           1
Encrypted:       no
Page size:       612 x 792 pts (letter)
Page rot:        0
File size:       34279 bytes
Optimized:       no
PDF version:     1.4
pdffonts resume-2.pdf
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
AAAAAA+CMUSerif-Bold                 CID TrueType      Identity-H       yes yes yes      4  0
BAAAAA+CMUSerif-Roman                CID TrueType      Identity-H       yes yes yes      5  0
```
</details>
<details>
<summary>Evidence: Focused regression results</summary>

```text

 RUN  v3.2.4 ~/.no-mistakes/worktrees/77ebc690db79/01M73PE7GTN3FEV2WS0MG6M89V

 ✓ tests/job-resume.test.ts (5 tests) 1309ms
   ✓ job-specific resume artifact boundary > renders private CMU PDF, validates exact bytes and keeps page-image review pending  1186ms
 ✓ tests/resume-profile.test.ts (41 tests) 1353ms
   ✓ canonical resume profile > renders complete canonical sections, local bold CMU, exact links and pending image review  1317ms
 ✓ tests/codex-resume-dispatch.test.ts (10 tests) 1426ms
 ✓ tests/linkedin-read-retries.test.ts (24 tests) 3320ms
 ✓ tests/job-workflow.test.ts (18 tests) 3599ms
   ✓ durable per-job workflow > runs intake through exact PDF attachment in the same thread and preserves manual-only outcomes  1274ms

 Test Files  5 passed (5)
      Tests  98 passed (98)
   Start at  18:38:34
   Duration  4.46s (transform 628ms, setup 0ms, collect 1.66s, tests 11.01s, environment 3ms, prepare 810ms)
```
</details>
- Outcome: 🔧 1 issue found → no changes applied ✅ across 2 runs (11m27s)
</details>

The pipeline section below retains its original head-bound receipts and findings as history. Current hosted layout/CI proof is above; later combined-head checks must be evaluated on that actual head.

## Pipeline

Updates from [git push no-mistakes](https://github.com/kunchenguid/no-mistakes)

<!-- no-mistakes-pipeline-attestation:v1 {"head_sha":"7192d8d0b3a0c7374e6cd179d101896bb511ff03","steps":[{"step":"intent","status":"completed"},{"step":"rebase","status":"completed"},{"step":"review","status":"completed"},{"step":"test","status":"completed"},{"step":"document","status":"completed"},{"step":"lint","status":"completed"},{"step":"push","status":"completed"},{"step":"pr","status":"running"},{"step":"ci","status":"pending"}]} -->

<details>
<summary>✅ **intent** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Rebase** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>🔧 **Review** - 5 issues found → auto-fixed (5) → no changes applied ✅</summary>

- 🚨 `src/core/job-workflow.ts:47` - Posting-version hashes omit separately parsed requirement fields. A newer alert changing only seniority or employmentType retains the old eligible decision and prepared PDF, so attachment proceeds without renewed review. Expand the shared fingerprint to include the persisted posting facts omitted here: seniority, employmentType, officeLocationRaw and compensationText/Min/Max/Currency. Affected sites: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues work, :135 processes it, :222 and :249 admit attachment; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Changing approved evidence after an attachment succeeds remotely but loses its response clears attachmentDelivery, including its uncertainty barrier. The next prepare overwrites the prepared inputs, and a newly approved PDF can be posted without reconciling the first delivery. Reject evidence changes for existing prepared/attempted work and preserve its records. Sibling sites: src/core/job-workflow.ts:85 also discards uncertain fit-delivery state when its key changes; :155 creates that changed key; :175-188 overwrite the prepared resume and handoff.
- ⚠️ `src/db/linkedin-store.ts:83` - An expired sending record bypasses a current rejection. If the process crashes after posting an alert but before saving its receipt, an operator can reject the job before restart; recovery nevertheless finds the root and creates a new thread. Enforce current admission before recovery performs another write while preserving receipts. Related sites: src/db/linkedin-store.ts:122-131 reclaims the expired send; src/core/linkedin-route.ts:72 supplies the hold, :87 reconciles the root, and :100-105 permits thread creation.
- ⚠️ `tests/linkedin-demo-inputs.test.ts:14` - These tests invoke the demo against ignored dist artifacts without building them. On a fresh checkout, scripts/linkedin-demo.mjs:24 exits before any tested behavior; cached dist can instead exercise older code. Ensure the tests consume freshly built artifacts or current TypeScript. All affected cases are tests/linkedin-demo-inputs.test.ts:19, :27 and :46; compiled consumers are scripts/linkedin-demo.mjs:18, :59 and :60. Neither the test script nor Vitest configuration prepares the build.
- ⚠️ `src/cli.ts:65` - Simplification: the new --details option has no consumer or observable behavior. No accepted workflow requirement needs an inert switch; remove this option rather than adding diagnostics functionality to justify it.

🔧 No changes applied.
12 issues (4 errors, 8 warnings) still open:

- 🚨 `src/core/job-workflow.ts:47` - Posting-version hashes omit separately parsed requirement fields. A newer alert changing only seniority or employmentType retains the old eligible decision and prepared PDF, so attachment proceeds without renewed review. Expand the shared fingerprint to include the persisted posting facts omitted here: seniority, employmentType, officeLocationRaw and compensationText/Min/Max/Currency. Affected sites: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues work, :135 processes it, :222 and :249 admit attachment; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Changing approved evidence after an attachment succeeds remotely but loses its response clears attachmentDelivery, including its uncertainty barrier. The next prepare overwrites the prepared inputs, and a newly approved PDF can be posted without reconciling the first delivery. Reject evidence changes for existing prepared/attempted work and preserve its records. Sibling sites: src/core/job-workflow.ts:85 also discards uncertain fit-delivery state when its key changes; :155 creates that changed key; :175-188 overwrite the prepared resume and handoff.
- ⚠️ `src/db/linkedin-store.ts:83` - An expired sending record bypasses a current rejection. If the process crashes after posting an alert but before saving its receipt, an operator can reject the job before restart; recovery nevertheless finds the root and creates a new thread. Enforce current admission before recovery performs another write while preserving receipts. Related sites: src/db/linkedin-store.ts:122-131 reclaims the expired send; src/core/linkedin-route.ts:72 supplies the hold, :87 reconciles the root, and :100-105 permits thread creation.
- ⚠️ `tests/linkedin-demo-inputs.test.ts:14` - These tests invoke the demo against ignored dist artifacts without building them. On a fresh checkout, scripts/linkedin-demo.mjs:24 exits before any tested behavior; cached dist can instead exercise older code. Ensure the tests consume freshly built artifacts or current TypeScript. All affected cases are tests/linkedin-demo-inputs.test.ts:19, :27 and :46; compiled consumers are scripts/linkedin-demo.mjs:18, :59 and :60. Neither the test script nor Vitest configuration prepares the build.
- ⚠️ `src/cli.ts:65` - Simplification: the new --details option has no consumer or observable behavior. No accepted workflow requirement needs an inert switch; remove this option rather than adding diagnostics functionality to justify it.
- 🚨 `src/core/job-workflow.ts:47` - Round 1 R1 remains: changing only seniority or employmentType preserves the posting fingerprint, so an earlier eligibility decision and PDF remain attachable without renewed review. Include all omitted persisted posting facts: seniority, employmentType, officeLocationRaw, compensationText, compensationMin, compensationMax and compensationCurrency. Affected paths: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues, :135 processes, :222 and :249 admit attachments; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Round 1 R2 remains: after an attachment succeeds but its response is lost, changed evidence clears attachmentDelivery and its uncertainty barrier. Preparation then overwrites the inputs, allowing a newly approved PDF to be sent without reconciling the first delivery. Reject input changes for prepared or attempted work while preserving records. Sibling sites: src/core/job-workflow.ts:85 discards uncertain fit state when the key changes; :155 creates that key; :175-188 overwrite prepared inputs and handoff.
- ⚠️ `src/db/linkedin-store.ts:83` - Round 1 R3 remains: after a crash leaves an expired sending record, an operator rejection is ignored by queue(), and recovery can create a new thread. Rejection during awaited delivery/readback similarly leaves the later write using stale admission. Preserve receipts and enforce current admission immediately before new external writes. Affected sites: src/db/linkedin-store.ts:122-131 reclaims sending records; src/core/linkedin-route.ts:72 supplies admission, :87 reconciles, :93 sends alerts and :99-105 finds/creates threads.
- ⚠️ `tests/linkedin-demo-inputs.test.ts:14` - Round 1 R4 remains: these tests launch the demo against ignored dist artifacts without preparing a fresh build. A clean checkout exits before the tested behavior; cached output can exercise older code. Make compiled consumers use freshly built artifacts or current TypeScript. Affected cases: tests/linkedin-demo-inputs.test.ts:19, :27 and :46; compiled consumers: scripts/linkedin-demo.mjs:18, :24 and :59-60. Neither the test script nor Vitest configuration builds first.
- ⚠️ `src/cli.ts:65` - Simplification: Round 1 R5 remains. The --details option is accepted but has no consumer or observable behavior. No workflow requirement needs it, and the recorded human decision explicitly requested removal. Remove this inert option without adding diagnostics functionality.
- ⚠️ `src/core/pipeline.ts:227` - A newer email for an unchanged posting silently erases a manual set-resume selection: spreading incoming replaces resumeMatch and draftPacket with automatic routing. The supported selection path is src/cli.ts:168-179 and :357-362; legacy merging at src/core/pipeline.ts:130 preserves that choice on equal scores. Preserve explicit resume_changed decisions when refreshing source fields. Related derived-state error: src/core/pipeline.ts:231-233 retains operator rejection while retaining an incoming draft that recommends shortlisting; regenerate the packet after resolving final operator state.
- ⚠️ `src/discord/linkedin-transport.ts:151` - Two concurrent fixture delivery processes can claim different jobs, read the same journal snapshot and overwrite each other&#39;s successful additions. SQLite then records delivered receipts missing from the journal, and restart skips their reconstruction. Every mutation shares this problem: src/discord/linkedin-transport.ts:159-170 alerts/threads, :173-176 fit messages and :183-188 attachments. Serialize journal mutations across processes. The remedy needs authorization because it adds cross-process coordination beyond the current fixture writer; the defect itself is concrete.

🔧 Fix applied.
6 issues (5 errors, 1 warning) still open:

- 🚨 `src/core/job-workflow.ts:47` - Posting-version hashes omit separately parsed requirement fields. A newer alert changing only seniority or employmentType retains the old eligible decision and prepared PDF, so attachment proceeds without renewed review. Expand the shared fingerprint to include the persisted posting facts omitted here: seniority, employmentType, officeLocationRaw and compensationText/Min/Max/Currency. Affected sites: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues work, :135 processes it, :222 and :249 admit attachment; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Changing approved evidence after an attachment succeeds remotely but loses its response clears attachmentDelivery, including its uncertainty barrier. The next prepare overwrites the prepared inputs, and a newly approved PDF can be posted without reconciling the first delivery. Reject evidence changes for existing prepared/attempted work and preserve its records. Sibling sites: src/core/job-workflow.ts:85 also discards uncertain fit-delivery state when its key changes; :155 creates that changed key; :175-188 overwrite the prepared resume and handoff.
- 🚨 `src/core/job-workflow.ts:47` - Round 1 R1 remains: changing only seniority or employmentType preserves the posting fingerprint, so an earlier eligibility decision and PDF remain attachable without renewed review. Include all omitted persisted posting facts: seniority, employmentType, officeLocationRaw, compensationText, compensationMin, compensationMax and compensationCurrency. Affected paths: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues, :135 processes, :222 and :249 admit attachments; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Round 1 R2 remains: after an attachment succeeds but its response is lost, changed evidence clears attachmentDelivery and its uncertainty barrier. Preparation then overwrites the inputs, allowing a newly approved PDF to be sent without reconciling the first delivery. Reject input changes for prepared or attempted work while preserving records. Sibling sites: src/core/job-workflow.ts:85 discards uncertain fit state when the key changes; :155 creates that key; :175-188 overwrite prepared inputs and handoff.
- 🚨 `src/core/job-workflow.ts:47` - Round 2&#39;s fingerprint fix leaves Remote eligibility changes unbound. Approve and prepare a remote posting with `Remote eligibility: Canada`, then ingest a newer observation changing only that field to `Canada; security clearance required`. Both locations remain accepted, but hydration discards the raw field and postingVersion remains unchanged, so the previous eligibility decision and PDF remain usable. Retain and fingerprint the exact eligibility text; extending the canonical persisted record requires authorization for the remedy. Related sites: src/core/pipeline.ts:96-110 drops the field; src/core/job-workflow.ts:63, :143, :223-225 reuse the unchanged version; src/core/codex-resume-dispatch.ts:76-77 admits the stale handoff; src/cli.ts:293 binds approval to that version.
- ⚠️ `src/core/job-workflow.ts:144` - Round 2&#39;s current-admission fix leaves enrichment paths behind. While processing eligible job A awaits delivery, revoke eligibility for queued job B through linkedin-eligibility. The batch still uses B&#39;s earlier snapshot; claim returns its updated record without checking eligibility, and B receives a fit message and prepared work. Revalidate current decision, operator hold and posting version after claim and before enrichment writes. Related sites: src/core/job-workflow.ts:160-171 sends fit and :175-200 prepares/publishes state; :248-253 checks attachment admission before the transport&#39;s awaited thread lookup, allowing revocation during that lookup to precede upload. src/discord/linkedin-transport.ts:98-99 and :120-128 need admission checked after read-only awaits, immediately before POST. Preserve existing receipts when admission fails.

🔧 Fix applied.
8 issues (5 errors, 3 warnings) still open:

- 🚨 `src/core/job-workflow.ts:47` - Posting-version hashes omit separately parsed requirement fields. A newer alert changing only seniority or employmentType retains the old eligible decision and prepared PDF, so attachment proceeds without renewed review. Expand the shared fingerprint to include the persisted posting facts omitted here: seniority, employmentType, officeLocationRaw and compensationText/Min/Max/Currency. Affected sites: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues work, :135 processes it, :222 and :249 admit attachment; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Changing approved evidence after an attachment succeeds remotely but loses its response clears attachmentDelivery, including its uncertainty barrier. The next prepare overwrites the prepared inputs, and a newly approved PDF can be posted without reconciling the first delivery. Reject evidence changes for existing prepared/attempted work and preserve its records. Sibling sites: src/core/job-workflow.ts:85 also discards uncertain fit-delivery state when its key changes; :155 creates that changed key; :175-188 overwrite the prepared resume and handoff.
- 🚨 `src/core/job-workflow.ts:47` - Round 1 R1 remains: changing only seniority or employmentType preserves the posting fingerprint, so an earlier eligibility decision and PDF remain attachable without renewed review. Include all omitted persisted posting facts: seniority, employmentType, officeLocationRaw, compensationText, compensationMin, compensationMax and compensationCurrency. Affected paths: src/core/pipeline.ts:227 replaces these facts; src/core/job-workflow.ts:56 queues, :135 processes, :222 and :249 admit attachments; src/core/codex-resume-dispatch.ts:76 admits planning; src/cli.ts:293 binds eligibility.
- 🚨 `src/core/job-workflow.ts:143` - Round 1 R2 remains: after an attachment succeeds but its response is lost, changed evidence clears attachmentDelivery and its uncertainty barrier. Preparation then overwrites the inputs, allowing a newly approved PDF to be sent without reconciling the first delivery. Reject input changes for prepared or attempted work while preserving records. Sibling sites: src/core/job-workflow.ts:85 discards uncertain fit state when the key changes; :155 creates that key; :175-188 overwrite prepared inputs and handoff.
- 🚨 `src/core/job-workflow.ts:47` - Round 2&#39;s fingerprint fix leaves Remote eligibility changes unbound. Approve and prepare a remote posting with `Remote eligibility: Canada`, then ingest a newer observation changing only that field to `Canada; security clearance required`. Both locations remain accepted, but hydration discards the raw field and postingVersion remains unchanged, so the previous eligibility decision and PDF remain usable. Retain and fingerprint the exact eligibility text; extending the canonical persisted record requires authorization for the remedy. Related sites: src/core/pipeline.ts:96-110 drops the field; src/core/job-workflow.ts:63, :143, :223-225 reuse the unchanged version; src/core/codex-resume-dispatch.ts:76-77 admits the stale handoff; src/cli.ts:293 binds approval to that version.
- ⚠️ `src/core/job-workflow.ts:144` - Round 2&#39;s current-admission fix leaves enrichment paths behind. While processing eligible job A awaits delivery, revoke eligibility for queued job B through linkedin-eligibility. The batch still uses B&#39;s earlier snapshot; claim returns its updated record without checking eligibility, and B receives a fit message and prepared work. Revalidate current decision, operator hold and posting version after claim and before enrichment writes. Related sites: src/core/job-workflow.ts:160-171 sends fit and :175-200 prepares/publishes state; :248-253 checks attachment admission before the transport&#39;s awaited thread lookup, allowing revocation during that lookup to precede upload. src/discord/linkedin-transport.ts:98-99 and :120-128 need admission checked after read-only awaits, immediately before POST. Preserve existing receipts when admission fails.
- ⚠️ `src/core/job-workflow.ts:106` - Round 3 introduces a permanent block for temporary admission denial. Revoke eligibility during the transport&#39;s thread lookup: beforeSend throws before any POST, but deliver persists blocked. Restoring eligibility for the same posting cannot resume because this return remains unconditional. Preserve the previous delivery state for known pre-POST admission denials, while retaining transport blocks and uncertainty barriers. Siblings: src/core/job-workflow.ts:184 fit callback, :264 PDF callback, :129-130 blocked persistence, :83-89 eligibility restoration, and :242 fit prerequisite; src/discord/linkedin-transport.ts:99, :128, :191 and :204 invoke admission before writes.
- ⚠️ `src/core/resume-profile.ts:83` - An explicit HTTP contact URL such as http://linkedin.com/in/alex is accepted after becoming https://http://linkedin.com/in/alex, whose hostname is http. The renderer repeats this conversion and silently embeds a broken resume link. Reject explicit non-HTTPS schemes while preserving supported scheme-less labels. Both contact.linkedin and contact.github are affected; sibling sites are src/core/resume-profile.ts:146 URL construction and :156 contact rendering.

🔧 Fix applied.
1 warning still open:

- ⚠️ `src/core/linkedin-route.ts:71` - Temporary initial-delivery holds become permanent blocks. After the root alert succeeds, reject the job while findThread awaits; the admission check then persists blocked. Restore operator approval before the next drain: queue only releases held records, and claim skips blocked forever, leaving this approved job without a thread or resume flow. The earlier admission fix (f4fd9f9) introduced this case; Round 4&#39;s R10 recovery leaves this sibling behind. Classify local admission denial as recoverable at admittedAlertLead, preserving receipts and uncertainty while retaining genuine transport blocks. Affected siblings: src/core/linkedin-route.ts:98 root admission, :111 thread admission, :124 status persistence; src/db/linkedin-store.ts:90 hold release and :123 terminal exclusion.

🔧 Fix applied.
2 warnings still open:

- ⚠️ `src/discord/linkedin-transport.ts:49` - Transient GET failures can permanently strand deliveries before their next POST. Let the root alert succeed, then let findThread time out: the delivery becomes uncertain, and subsequent successful lookups finding no thread hit linkedin-route.ts:111 forever, although thread creation never started. Fit/PDF thread-check failures similarly await nonexistent receipts. Rounds 4–5 fixed local admission denials but left this transport sibling. Classify transient GET failures as retry at the shared request boundary; preserve POST uncertainty, permission blocks and any existing reconciliation requirement. Siblings: src/discord/linkedin-transport.ts:57 and :58 classify server/unreadable responses, :98 and :121 perform enrichment preflights, :137 looks up threads; src/core/linkedin-route.ts:110 and :111 persist the stranded transition; src/db/linkedin-store.ts:132 promotes uncertainty; src/core/job-workflow.ts:115, :120 and :137 manage reconciliation and attempt state.
- ⚠️ `src/core/codex-resume-dispatch.ts:115` - Simplification: the isolated-runner execution mode and durable dispatch receipts exceed the accepted offline preparation/planning milestone, which defers actual workflow Codex execution. Only tests call this execution API; validated private planning does not require it. Recommend removing the execution/receipt machinery while retaining planning. Related components: src/core/codex-resume-dispatch.ts:44 runner type, :45 receipt protocol, :100 persistence and :108 execution-output validation; tests/codex-resume-dispatch.test.ts:35 onward exercises execution; docs/linkedin-workflow.md:52 describes it. This is a scope decision, not evidence that live execution occurred.

🔧 Fix applied.
✅ Re-checked - no issues remain.
</details>

<details>
<summary>🔧 **Test** - 1 issue found → no changes applied ✅</summary>

- ⚠️ live validation verdict: inconclusive (9 of 10 scenarios were driven live against the product); untested: Render and inspect CMU PDFs, attach approved exact bytes to original fixture threads, and verify attachment replay
- Live validation: ⚠️ inconclusive - 9 of 10 scenarios driven live against the product

| Scenario | Result | Live | Evidence |
| --- | --- | --- | --- |
| Ingest captured synthetic Gmail and prepare eligible jobs while holding needs-review and ineligible jobs | ✅ pass | live | offline-summary.json; cli-transcript.json |
| Approve jobs with unmatched evidence and receive prepared resumes even at fit score 1 | ✅ pass | live | offline-summary.json: lowFitEligiblePrepared |
| Replay intake across CLI processes without duplicating threads or changing journal and prepared-input hashes | ✅ pass | live | cli-transcript.json; offline-summary.json |
| Supply changed or incomplete candidate/evidence pairs and receive rejection without overwriting saved inputs | ✅ pass | live | cli-transcript.json |
| Reject unauthorized review, block planning after rejection or eligibility revocation, and resume after explicit restoration | ✅ pass | live | cli-transcript.json |
| Recover initial thread delivery after interrupted, server-error, or unreadable GET responses without resending the successful root | ✅ pass | live | http-recovery.json |
| Reapprove a job rejected during thread lookup and resume its original root, while genuine permission blocks remain terminal | ✅ pass | live | http-recovery.json |
| Reject explicit non-HTTPS contact schemes and preserve valid contact links and approved canonical resume content | ✅ pass | live | contacts.json; synthetic-profile.png |
| Generate execution-blocked Codex plans and reject attachment without visual approval while leaving applications manual | ✅ pass | live | cli-transcript.json; offline-summary.json |
| Render and inspect CMU PDFs, attach approved exact bytes to original fixture threads, and verify attachment replay | ⏸️ untested | no | Chrome and Poppler are available, but the required portfolio CSS, CMU fonts, and layout-check scripts are absent from this worktree. A separate disposable local portfolio directory reached the missing… |

- <code>Captured initial `git status --short`, inspected the base-to-target diff, and checked Node, Chrome, and Poppler availability.</code>
- <code>Provisioned ephemeral Node 22 with `pnpm --package=node@22 dlx node --version`; transpiled current sources into a disposable runtime without static analysis.</code>
- <code>Ran the actual `linkedin-demo.mjs --phase connections` and separate-process CLI verification for intake, low-fit preparation, replay, paired inputs, review authorization, eligibility restoration, blocked planning, and attachment approval.</code>
- `Ran the real Discord transport against a disposable loopback HTTP service for interrupted/503/unreadable GET recovery, admission holds, and terminal 403 blocks.`
- `Executed canonical preparation/rendering functions for contact URL rejection and valid generated HTML; captured and inspected a Chrome screenshot.`
- `Ran targeted Node 22 Vitest selectors: linkedin-read-retries, linkedin-route, job-workflow-admission, discord-review-actions, linkedin-eligibility-version, codex-resume-dispatch, resume-profile, job-resume, gmail-linkedin, fit-scoring, job-workflow, and connection-cli.`
- `Attempted workspace-local PDF preparation; recorded missing renderer assets. Four environment-dependent rendering tests were skipped.`
- <code>Removed disposable runtime, database, and Chrome-profile files; final `git status --short` was clean.</code>

🔧 No changes applied.
✅ Re-checked - no issues remain.
- Live validation: ✅ go - 7 of 7 scenarios driven live against the product

| Scenario | Result | Live | Evidence |
| --- | --- | --- | --- |
| Ingest synthetic LinkedIn alerts and prepare only explicitly eligible jobs in their original fixture threads | ✅ pass | live | intake.json, connections.json, prepare.json |
| Render and visually inspect two complete canonical resumes with correct targets and embedded CMU fonts | ✅ pass | live | resume-1.png, resume-2.png, pdf-properties.log |
| Attempt attachment with a wrong PDF hash or without visual approval and observe rejection without journal changes | ✅ pass | live | attachment-guards.json |
| Approve inspected PDFs and attach matching bytes to each original fixture thread | ✅ pass | live | attach.json, replay-proof.json |
| Repeat all five demo phases in separate processes while preserving threads, receipts, PDF hashes and delivery journal | ✅ pass | live | replay-proof.json, replay-connections.json |
| Supply incomplete or changed paired inputs and observe rejection without overwriting saved inputs or delivery state | ✅ pass | live | paired-input-guards.json |
| Complete offline review and planning while execution stays blocked and applications remain manual | ✅ pass | live | connections.json, replay-connections.json, final-leads.json |

- <code>`pnpm build` — prepared the runnable CLI; exit 0.</code>
- <code>`env JOB_OPS_PORTFOLIO_ROOT=~/coding/portfolio-site pnpm exec vitest run tests/job-resume.test.ts tests/resume-profile.test.ts tests/job-workflow.test.ts tests/linkedin-read-retries.test.ts tests/codex-resume-dispatch.test.ts` — exit 0, no skips.</code>
- <code>Drove `pnpm exec node scripts/linkedin-demo.mjs` through intake, connections, prepare, attach and state using isolated synthetic inputs.</code>
- `Visually inspected both generated PNGs before approving their bound PDF hashes.`
- `Executed CLI rejection checks for wrong hashes, absent visual approval, missing paired inputs and changed candidate inputs.`
- `Repeated all five phases in separate processes and compared journal hashes, stable state, receipts and delivered PDF bytes.`
- <code>Ran `pdfinfo` and `pdffonts` against both retained PDFs; queried final leads through `show-lead`.</code>
- `Removed disposable worktree data and confirmed no tracked changes remained.`
</details>

<details>
<summary>✅ **Document** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Lint** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Push** - passed</summary>

✅ No issues found.
</details>
