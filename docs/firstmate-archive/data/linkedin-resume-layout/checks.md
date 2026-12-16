# Checks

Run from the assigned openclaw worktree; no sudo. All direct CLI invocations use the existing pnpm Node22 launcher. Real output stays in this private task directory.

## Observed commands and results

- `pwd -P`, `git rev-parse --show-toplevel`, `git status --short`: assigned disposable path matched; initial status empty. `git checkout -b fm/linkedin-resume-layout --`: success; initial HEAD/origin base7192d8d0b3a0c7374e6cd179d101896bb511ff03.
- `no-mistakes doctor`: daemon running, Codex runnable; no update/restart/init required by its output. No validation run launched.
- `pnpm exec node --version`:v22.15.0. `pnpm install --frozen-lockfile`:exit0,96 packages; no lock/config change.
- `JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/portfolio-site JOB_OPS_LAYOUT_PROOF_DIR=/home/kevin/coding/firstmate/data/linkedin-resume-layout/red-final pnpm exec vitest run tests/resume-layout.test.ts`:intentional RED, expected18pt horizontal inset error; red-final.log.
- Same environment command with green-final and `tests/resume-layout.test.ts tests/resume-profile.test.ts tests/job-resume.test.ts`:exit0,47 passed; focused.log. Three target controls share identical word boxes with canonical context.
- `JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/portfolio-site pnpm test`:final exit0,278 passed,25 files,0 skips; final-tests.log. Includes readable long-target and deliberate multipage rejection.
- `pnpm build`:final exit0; final-build.log. `git diff --check`:exit0, no output.
- `pnpm exec node scripts/linkedin-demo.mjs --output-dir /home/kevin/coding/firstmate/data/linkedin-resume-layout/synthetic-demo --phase intake --candidate fixtures/resume/representative-candidate.json --evidence fixtures/resume/representative-evidence.json`:exit0. Same demo `--phase prepare --portfolio-root /home/kevin/coding/portfolio-site`:exit0,2 awaiting_visual_review; synthetic-intake/prepare JSON/stderr retained.
- Equivalent private-demo intake uses the immutable offline-2026-11-10/inputs/candidate.json and approved-evidence.json; prepare:exit0,2fit1 drafts. Private source hashes/provenance preserved.
- `pnpm exec node /home/kevin/coding/firstmate/data/linkedin-resume-layout/proof.mjs`:exit0; original/inset-only/canonical/final metrics, source/input hashes and exact visual-review manifest. Read-only canonical source, no build/calibration.
- Exact original supplied PNGs/reference,4new demo PNGs and3matched canonical/generated control PNGs inspected via view_image. Canonical controls rasterized with `pdftoppm -f 1 -singlefile -scale-to 1400 -png`; same scale as adapter previews. No clipping/overlap; regular/bold distinction visible.
- `python3 /home/kevin/coding/firstmate/data/linkedin-resume-layout/replay-proof.py`:exit0 after correcting helper's invented status assertion. Four exact hash-approved PDFs attached via demo attach, two per run; fresh Node processes repeat phases twice. Binding equality, inspected hashes and second journal byte equality pass. Logs/manifests retained. The initial helper failure had no application defect or receipt change.
- `pdfinfo` and `pdffonts` on all4 exact attached PDFs:exit0,1Letter page, embeddedCMUSerif-Roman/Bold only. Post-replay PDF/PNG hashes still equal visual manifest.
- Canonical postmortem-memory `check --postmortem` reports new/unregistered local incident hash; registration belongs to Firstmate and is outside this worker's write grant. postmortem-check.json retains exact result.

## Reusable manual plan

Use existing demo phases with a fresh output directory and paired representative synthetic files (or separately approved private inputs). Prepare with read-only portfolio root; inspect every returned exact PNG for readable wrapping, bounds, complete approved text and no clipping; only then attach that PDF hash. Repeat phases in separate processes and compare original thread/receipt/hash IDs. Keep artifacts together, and never replace old approvals or add held text to fill space. See docs/smoke-tests.md and docs/linkedin-workflow.md.

- Post-proof immutable manifest verification: all3 supplied private input/provenance hashes and all12 bound portfolio source/font hashes still match the original immutable manifest. Exit0.

## Final published-head handoff — CI human blocked

- Commit/clean head: `2516d886c01346cb482e46919c3e6bedcaa67ed4`, subject `fix: match canonical resume print context`; branch `fm/linkedin-resume-layout`. Final tracked/untracked inventory empty. No commit followed pipeline launch.
- Pipeline: `01M742WNFD39GHGY0W15KQ0CPP`, Codex-only with medium runtime. Intent, rebase, review, test, document, lint, push and PR stages completed with no findings or fixes. Native test phase returned go with47focused checks and fresh synthetic PNG/attachment/replay proof; it did not run a full-suite/build phase.
- Publication: https://github.com/Kevin-Mok/openclaw/pull/2 ; open, draft:no, merged:false. Forge base `fm/job-search-1h-sprint`, head `fm/linkedin-resume-layout`, exact pushed SHA2516d886c01346cb482e46919c3e6bedcaa67ed4. Supported `axi sync --check` and `axi sync` confirm already_synchronized/equal with live upstream and clean local head.
- Fresh post-push independent proof: environment-enabled full278tests/25files/0skips, exit0 (17.39s); build exit0. Renderer/test/fixture SHA256s match both inspected implementation and committed blobs. Fresh synthetic/private CLI replays preserve inspected PDF/PNG hashes, original threads and attachment receipts; second fixture-journal replay is byte-identical. Original evidence is preserved; new proof is under `pushed-head-replay-proof/`.
- Public body readback excludes Intent, candidate name/contact and approved private claim text. Source/approved-input boundaries and portfolio read-only status remain intact.
- Actual CI blocker: forge reports0workflows,0check-runs,0commit statuses, combined pending. Native CI remains running/waiting for checks. This is NOT checks-passed, green, done or a merge. No waiver, CI/no_ci/config change, direct push or merge occurred. Daemon remains running; run/worktrees and predecessor custody preserved.
- Firstmate inbox003 acknowledged. Human record `job-search-delivery-followup-20261110` covers the CI delivery blocker and incident registrations. Decision key `ci-check-registration`; Firstmate owns transfer/resolution outside this task. No new approval is inferred.
- Existing bounded drive02 remains allowed to return normally by approximately2026-11-11T01:33:43Z; its `drive-02.result.json` captures the eventual return. No drive03 or further idle retries will be launched. This is a durable pause awaiting Firstmate's resolution of missing check registration.

## 2026-11-11 readiness reconciliation — supersedes missing-CI pause

Firstmate inbox004/005 read and acknowledged. Current worker runtime independently attested from live ancestor PID828871: `codex --model gpt-6.1-sol -c model_reasoning_effort="medium"`. No new validator phase was launched during this follow-through; the supported reattach resumed the existing CI monitor only, so no new validator argv was inferred or claimed.

Existing native run `01M742WNFD39GHGY0W15KQ0CPP` reattached without start flags and returned exit0, `outcome: checks-passed`. Its persisted/submitted/pushed validation identity remains `2516d886c01346cb482e46919c3e6bedcaa67ed4`. Local clean HEAD remains that exact commit; no files/refs were changed.

Published current https://github.com/Kevin-Mok/openclaw/pull/2 head is `bbdbcebf75493932cff45cbae6e039978491ae08`, base `fm/job-search-1h-sprint`, open, draft:false, merged:false, merge_state:clean. GitHub reports two completed successful `Node 22 tests and build` check runs, both explicitly bound to that published head. Check URLs and exact API output are in resume-forge-checks.txt.

GitHub confirms https://github.com/Kevin-Mok/openclaw/pull/3 merged externally by Kevin-Mok at2026-11-11T19:36:30Z, source `d817d89dcb5a76f5cb3027b5a8c33ec930f1e712`, published merge `bbdbcebf75493932cff45cbae6e039978491ae08`. Source and published merge have the identical tree `ddf81aa20729a7345ff7e389ce52d7083d497eb1`. Firstmate reports that source was validated; this worker independently confirmed source/merged-tree identity and actual published-head CI. The native run's older persisted head must not be presented as its own re-review of the external combined commit.

Supported `axi sync --check` refused `remote_advanced` / `blocked_remote_advanced`: remote includes commits outside the persisted push binding, and no next_action was offered. Per inbox005 this is the expected custody safety after the external merge, not a request for source-copy mutation. No retry, adopt, reset, manual move, rebase, direct push, abort/restart, extra review/test, CI/config change or merge was performed.

Exact readiness guard at last read: expected published SHA confirmed, correct integration base, non-draft, clean, unmerged, two successful checks. No additional guard issue observed. Root owns guarded merge under the already approved sequence; worker does not merge. The old ci-check-registration pause is resolved by actual registered successful checks. All earlier proof/history remains retained.

## Delivery metadata repair — 2026-11-11

Firstmate inbox006 acknowledged; sole metadata editor. Existing readiness return remains drive-resume01.stdout: native01M742WNFD39GHGY0W15KQ0CPP checks-passed at persisted/local2516d886c01346cb482e46919c3e6bedcaa67ed4, distinct from publishedbbdbcebf75493932cff45cbae6e039978491ae08. No additional pipeline action was needed or taken.

- Updated https://github.com/Kevin-Mok/openclaw/pull/2 title to `fix: align resumes, add CI and preserve duplicate holds`. Rewrote its current description around final layout context, audited duplicate-hold retention, hosted Node22 tests/build and mandatory synthetic PDF proof. Historical layout-only testing, receipts, screenshots and original pipeline section remain clearly labeled historical.
- Updated https://github.com/Kevin-Mok/openclaw/pull/1 body: preserved the original workflow description; promoted actual successful hosted CI support/Python previews and proof; moved old sparse screenshots/testing into a clearly retired historical section. The original pipeline section is retained byte-for-byte. No prior receipt/attestation was rewritten as current combined-head proof.
- Successful run https://github.com/Kevin-Mok/openclaw/actions/runs/43086912602 is completed/success atd817d89dcb5a76f5cb3027b5a8c33ec930f1e712. Its synthetic artifact is present/unexpired; supplied tests.log reports286passed across26files. Published source/merge tree binding is documented, with an explicit warning that a later parent combined head needs its own CI.
- Inspected the exact supplied hosted support/Python PNGs. Existing public attachment URLs from the validated source evidence are byte-identical by SHA256: supportd7a6111a8d9539d0c0ce1417cb8f1571dd2aa00e0271b66be4c7741965607a45, pythonb8eedc253220792ee5f9d5f6492b17069ff2b61b14bfbe1707d336460ae36f80. Reused those URLs in both current descriptions; no private artifacts were uploaded.
- Actual tooling issue: default gh2.86.0 caused gh-axi --attach to refuse before any edit;2.99.0+ is required. No upgrade/login/config change or workaround upload was attempted. The compatible resolution was supported --body-file edits referencing the already-hosted identical synthetic images. metadata-attachment-compatibility.md records the incident and lookup; root retains canonical incident registration.
- Remote readback matches both prepared bodies exactly. Original pipeline tails preserved byte-for-byte. Privacy checks exclude real candidate name/contact/claim text and Intent sections. Draft source/body diffs, readbacks, hashes and API snapshots are task-private files named pr1/pr2-body-*, metadata-readback-proof.json and metadata-ci-*.
- Latest readback: layout follow-up https://github.com/Kevin-Mok/openclaw/pull/2 is externally merged/closed atbbdbcebf75493932cff45cbae6e039978491ae08. Parent https://github.com/Kevin-Mok/openclaw/pull/1 is open/unmerged atnew combined heade35fa88aad88c663bfeeaf73e3fc5863d06cd6f2. This worker performed no merge and makes no claim of CI readiness for that new parent head. Root owns combined-head CI and guarded delivery.
- No source edits, commits, extra tests, other-run pipeline actions, branch/ref moves or merges. Local worktree remains clean at2516d886c01346cb482e46919c3e6bedcaa67ed4.
