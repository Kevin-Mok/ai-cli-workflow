## Summary

Match generated resumes to the canonical portfolio Letter layout, preserve audited duplicate holds after posting refresh, and add hosted CI with mandatory synthetic PDF proof.

```diff
- Resume CSS without the canonical surrounding page context
+ Canonical reset, heading rhythm and horizontal wrapper inset
+ Audited duplicate holds retained across refreshed postings
+ Node 22 hosted tests/build with pinned renderer assets and PDF artifacts
```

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

## Merge Danger

**Door:** Two-way. The layout, hold-preservation fix and CI changes are reversible; existing immutable inputs and delivery receipts must be preserved when reverting.

**Blast Radius:** Job workflow and CI. Approved-claim routing, held exclusions, local fonts, manual application review and production-send boundaries remain in force.

<details>
<summary>Historical layout-only validation — preserved with its original hashes and receipts</summary>

## What Changed

- Match resume PDFs to the canonical print context with a 16px root, global spacing reset, heading line-height, and horizontal wrapper inset.
- Add representative synthetic resume fixtures and same-content PDF geometry regression coverage for normal titles, wrapping titles, and overflow rejection.
- Update layout review guidance, smoke checks, continuation instructions, and implementation records.

## Risk Assessment

✅ Low: The reviewed changes preserve approval, privacy, admission and receipt boundaries, and the layout correction has focused same-content geometry coverage with no substantiated material defects.

## Testing

Focused checks and real Chrome/PDF rendering passed, including canonical geometry, wrapping, overflow rejection, sparse-content controls, visual inspection, and fixture attachment replay. A Node ABI setup mismatch was resolved with a worktree-local Node22 runtime. Real operator profiles and live services were not accessed; full-suite, build, lint, and other pipeline phases were not run.

- Live validation: ✅ go - 6 of 6 scenarios driven live against the product

| Scenario | Result | Live | Evidence |
| --- | --- | --- | --- |
| Render complete approved synthetic profiles for both job targets with canonical Letter geometry and readable CMU typography | ✅ pass | live | Developer/support PNGs and verification-results.json: zero word-box differences against canonical same-content renders; horizontal bounds approximately 32.25–579.75pt. |
| Render a long target title without clipping, stretching, or changing canonical wrapping | ✅ pass | live | Long-title PNG, long-geometry.json, and environment-enabled resume-layout.test.ts executing production rendering. |
| Reject overflowing content instead of silently compressing or omitting it | ✅ pass | live | resume-layout.test.ts rendered the deliberately oversized profile and observed exactly-one-page rejection. |
| Separate the original geometry defect from sparse content without adding filler | ✅ pass | live | controls.json and inspected sparse PNG: previous renderer left edge 14.249999pt; corrected sparse rendering 32.249999pt with only two supplied claims. |
| Preserve approved profile text while excluding statements outside the selected evidence | ✅ pass | live | Environment-enabled resume-profile.test.ts rendered and extracted the actual PDF, checking required sections and exclusion of unrouted statements. |
| Inspect fresh pages, attach their exact hashes to fixture threads, and replay in separate processes without duplicate receipts | ✅ pass | live | prepare.json, inspected exact demo PNGs, attach.json, intake-replay.json, prepare-replay.json, and attach-replay.json. |

![Developer resume](https://github.com/user-attachments/assets/05fac287-0cc1-492a-b661-0e7a08035316)
![Support resume](https://github.com/user-attachments/assets/83eec8a6-56bb-4332-83ba-744e1be2b257)
![Long-title wrapping](https://github.com/user-attachments/assets/00082d3f-0392-4428-83c8-52bed18aa84a)
<details>
<summary>Evidence: Geometry and replay measurements</summary>

```text
{
  "replay": "identical PDF hashes, threads and attachment receipts across separate processes",
  "geometry": {
    "developer": {
      "words": 273,
      "maxDeltaPts": 0,
      "left": 32.249999,
      "right": 579.750445
    },
    "support": {
      "words": 272,
      "maxDeltaPts": 0,
      "left": 32.249999,
      "right": 579.750445
    },
    "long": {
      "words": 281,
      "maxDeltaPts": 0,
      "left": 32.249999,
      "right": 579.750445
    }
  }
}
```
</details>
<details>
<summary>Evidence: Replayed attachment receipts</summary>

```text
{
  "phase": "attach",
  "attached": [
    {
      "workId": "008bb6a4f2476ff6730c64513af12dbb3978fbc70e363ecd12d8c4d7ec1251b8",
      "status": "delivered",
      "threadId": "fixture-thread-fixture-message-ca66e63f5d97a7e100c1da46",
      "sha256": "016a01226ddb0c633b94d1b7c247d6b7fc49da68be84cfd6db8b81738f4df513",
      "receipt": "fixture-attachment-98230aa8cc3c554678a0c6ac"
    },
    {
      "workId": "ff52b08a5777865ac25537978a0aaeaff2e1699e2728586bdd96782bc760e8d0",
      "status": "delivered",
      "threadId": "fixture-thread-fixture-message-18f650ac42374c675ed0caaf",
      "sha256": "ae189b13e34bba7d46b1d27eae50c28b9ad7fbbeef7633e903e9d00065f9773c",
      "receipt": "fixture-attachment-71dede8a72d9c9332ae241ea"
    }
  ],
  "manualApplication": "No application submitted or automatically marked applied."
}
```
</details>
<details>
<summary>Evidence: Original defect and sparse-content control</summary>

```text
{
  "before": {
    "pdf": "~/.no-mistakes/evidence/01M742WNFD39GHGY0W15KQ0CPP/before/ae5da64cdf86784bbbecb79d41e3f07702bf1d0345eab0f800b445f9629443ff.pdf",
    "preview": "~/.no-mistakes/evidence/01M742WNFD39GHGY0W15KQ0CPP/before/ae5da64cdf86784bbbecb79d41e3f07702bf1d0345eab0f800b445f9629443ff.png",
    "leftPts": 14.249999
  },
  "sparse": {
    "pdf": "~/.no-mistakes/evidence/01M742WNFD39GHGY0W15KQ0CPP/sparse/52ed8e87c2ee300ef091fcea4e613d8e5a49aa5d9b4b09f060e0e5f285535f2f.pdf",
    "preview": "~/.no-mistakes/evidence/01M742WNFD39GHGY0W15KQ0CPP/sparse/52ed8e87c2ee300ef091fcea4e613d8e5a49aa5d9b4b09f060e0e5f285535f2f.png",
    "leftPts": 32.249999,
    "claims": 2
  },
  "observed": "Prior renderer reproduces 18pt left inset defect; sparse content retains canonical inset without filler."
}
```
</details>

</details>

The pipeline section below is the original layout run, whose persisted head remains `2516d886c01346cb482e46919c3e6bedcaa67ed4`. Its supported reattach returned `checks-passed`; it must not be described as a new native re-review of the externally merged CI/duplicate-hold commit. Current hosted-head proof and identical source-tree binding are above.

## Pipeline

Updates from [git push no-mistakes](https://github.com/kunchenguid/no-mistakes)

<!-- no-mistakes-pipeline-attestation:v1 {"head_sha":"2516d886c01346cb482e46919c3e6bedcaa67ed4","steps":[{"step":"intent","status":"completed"},{"step":"rebase","status":"completed"},{"step":"review","status":"completed"},{"step":"test","status":"completed"},{"step":"document","status":"completed"},{"step":"lint","status":"completed"},{"step":"push","status":"completed"},{"step":"pr","status":"running"},{"step":"ci","status":"pending"}],"live_validation":{"verdict":"go","live":6,"total":6}} -->

<details>
<summary>✅ **intent** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Rebase** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Review** - passed</summary>

✅ No issues found.
</details>

<details>
<summary>✅ **Test** - passed</summary>

✅ No issues found.
- Live validation: ✅ go - 6 of 6 scenarios driven live against the product

| Scenario | Result | Live | Evidence |
| --- | --- | --- | --- |
| Render complete approved synthetic profiles for both job targets with canonical Letter geometry and readable CMU typography | ✅ pass | live | Developer/support PNGs and verification-results.json: zero word-box differences against canonical same-content renders; horizontal bounds approximately 32.25–579.75pt. |
| Render a long target title without clipping, stretching, or changing canonical wrapping | ✅ pass | live | Long-title PNG, long-geometry.json, and environment-enabled resume-layout.test.ts executing production rendering. |
| Reject overflowing content instead of silently compressing or omitting it | ✅ pass | live | resume-layout.test.ts rendered the deliberately oversized profile and observed exactly-one-page rejection. |
| Separate the original geometry defect from sparse content without adding filler | ✅ pass | live | controls.json and inspected sparse PNG: previous renderer left edge 14.249999pt; corrected sparse rendering 32.249999pt with only two supplied claims. |
| Preserve approved profile text while excluding statements outside the selected evidence | ✅ pass | live | Environment-enabled resume-profile.test.ts rendered and extracted the actual PDF, checking required sections and exclusion of unrouted statements. |
| Inspect fresh pages, attach their exact hashes to fixture threads, and replay in separate processes without duplicate receipts | ✅ pass | live | prepare.json, inspected exact demo PNGs, attach.json, intake-replay.json, prepare-replay.json, and attach-replay.json. |

- <code>`pnpm install --frozen-lockfile` materialized project dependencies.</code>
- <code>Ran `pnpm exec vitest run tests/resume-layout.test.ts tests/job-resume.test.ts tests/resume-profile.test.ts` with JOB_OPS_PORTFOLIO_ROOT and JOB_OPS_LAYOUT_PROOF_DIR set, under PATH Node18 and subsequently Node22.15.0; 47 checks passed with no skips.</code>
- <code>Transpiled application sources solely to launch the real CLI; drove `scripts/linkedin-demo.mjs` intake, prepare, inspected-PNG attachment, and separate-process replay using a disposable database and fixture journal.</code>
- `Inspected fresh developer, support, long-title, sparse-control, and exact attachment PNGs.`
- `Rendered the preceding renderer with identical synthetic content to reproduce the 18pt inset defect; compared PDF word boxes against canonical output.`
- `Verified replay preserves PDF hashes, thread IDs, and attachment receipts; removed temporary runtime and compiled application outputs.`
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
