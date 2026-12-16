# LinkedIn resume layout report

The isolated follow-up corrects demonstrated canonical print-context differences while keeping sparse synthetic inputs, held real claims and renderer geometry separate. Implementation is ready for the authorized local commit and later Firstmate-controlled validation.

## Cause and correction

Trigger: comparison of the two supplied synthetic screenshots against the full portfolio PDF. The screenshots contain only3 bullets; the default transport demo is smaller still. The private approved profile excludes held intro/two bullets. These are content limits, not authorization to fill the page.

History: `4a5c2ef` introduced canonical rendering but copied only fonts/resume CSS. Missing external context was the global reset, heading rhythm and page-wrapper inset. The adapter now supplies that minimum context:16px root, zero default margins/padding,1.3 heading line-height,1.5rem inset. Canonical print variables and local fonts remain unchanged.

Defining RED: red-final.log reports14.249999pt versus32.25pt left bound, an18pt error. Matched-content control uses actual read-only base/typography/utility/resume sources with equivalent canonical wrapper, preserving identical approved synthetic markup. It does not claim full original React/header/held-content parity. Original and control pages are Letter, with identical embedded regular/bold CMU; this disconfirms wrong paper/font family as the cause. Inset-only counterfactual corrects horizontal bounds but not vertical rhythm.

| Control | Left/right pt | Bottom whitespace pt |
| --- | --- | --- |
| Matched synthetic before |14.25 /597.75 |64.465 |
| Same content, inset only |32.25 /579.75 |64.465 |
| Canonical context and final normal targets |32.25 /579.75 |55.465 |
| Final long wrapping target |32.25 /579.75 |40.465 |
| Prior private approved profile (historical) |14.25 /597.75 |163.465 |
| Fresh private approved profile, both targets |32.25 /579.75 |107.215 |

Normal nominal font sizes remain12.818pt body,15.638pt section heading,14.484pt company and13.843pt role; word boxes verify glyph size, wrapping, bullet indentation, section gaps and last baseline against the matched source context. All word-coordinate differences are0pt for the three final controls (tolerance0.3pt). The first text edge remains4.894pt. Remaining differences from the full reference33.715pt bottom whitespace are not concealed by stretching, filler or restored holds.

## Verification and artifacts

Final full suite278 passed,25 files,0 skipped, exit0; build exit0. Focused47 passed before the explicit overflow assertion was added; final full run includes that assertion. A long target wraps onto a second header line and stays readable; a deliberately combined overlong title/project/role is rejected as multi-page. Existing required-text, escaping, link, approved-routing, input-hash, CMU, eligibility and receipt tests pass.

`measurements-and-visual-review.json` holds exact PDF/PNG paths/hashes, source/input hashes, measurements and four pre-attachment visual approvals. `green-final/` contains three same-content controls and their1400px canonical/generated previews; all were visually inspected. `synthetic-demo/` contains clearly synthetic representative public-proof PDFs. `private-demo/` contains immutable paired approved-input proof and must remain private. Original proof was not overwritten. Full font/page diagnostics accompany each of the4 attached drafts. No contacts or real claim text belong in public review prompts or artifacts.

`synthetic-replay-proof.json` and `private-replay-proof.json`: each has two exact inspected hashes attached to original threads. Separate Node22 processes repeated connections/intake/prepare/attach, preserving artifact/thread/attachment bindings. The second complete replay retained identical fixture-journal bytes. After all revalidation/replay, PDF and PNG hashes still match the pre-attachment visual review. No workflow model calls or live sends occurred.

## Incident and limits

Task-private replay helper wrongly expected `manual_review`; actual CLI state is `delivered`. Corrected only the helper; both proofs reran successfully. Local incident is `docs/postmortem/2026-11-10-resume-layout-proof-status.md`, SHA2567b1a21ee2529a369784e9a63038a5efcd42f763432da2efbceefbc1d60b54cb0. Canonical helper reports it as new/unregistered. Firstmate owns cross-repo registration; the worker cannot write `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` under this task's outside-write grant. No installed copy was changed.

The first intentional layout RED attempt stopped at existing text validation because a synthetic hyphenated token wrapped across lines. Rephrased only synthetic fixture wording before obtaining the defining geometry RED; production exact-text validation was preserved. This does not establish unrestricted arbitrary-length input support. Full original portfolio React rendering was not built or run; the comparison isolates canonical style context around identical safe markup. Contact icons and held intro/bullets are deliberately not restored.

## Delivery and continuation

Start: clean detached7192d8d0b3a0c7374e6cd179d101896bb511ff03 in the assigned disposable worktree; branchfm/linkedin-resume-layout created. Initial pwd/top-level matched. No other worktree, predecessor branch/run, portfolio, shared daemon/config, external service or stopped project changed. Pipeline/PR outcome: not started; local implementation handoff precedes Firstmate authorization. Target remainsfm/job-search-1h-sprint, never default main. No direct push or merge.

Atomic plan: plans/linkedin-resume-layout.md. Docs: README scope bullet, runbook, grouped smoke checks, continuation prompt, local incident/lesson. Commit suggestion: `fix: match canonical resume print context`.

Cursor prompt: Read plans/linkedin-resume-layout.md and this private report/checks, verify current head and custody, preserve the exact approved-content boundaries and final inspected artifacts. Do not edit, push or launch pipeline until Firstmate authorizes the final commit. Then use Codex-only native no-mistakes with every gate, no --yes, --no-publish-intent and --base-branch fm/job-search-1h-sprint. Escalate all ask-user findings; never change CI or rewrite prior history.

Rollback is a focused authorized revert of the adapter change; retain all historical inputs/receipts. Corrected bytes require fresh runs and visual approval. Live acceptance, hiring quality, unrestricted long input, native no-mistakes and CI remain unverified/unperformed.

Firstmate inbox001 acknowledged: native Codex-only validation authorized after the focused commit and clean status, preserving basefm/job-search-1h-sprint, all gates, no-publish-intent, no --yes and predecessor custody. Root retains incident registration.

Committed2516d886c01346cb482e46919c3e6bedcaa67ed4 (`fix: match canonical resume print context`), final inventory clean. Firstmate inbox001 authorized full native Codex-only validation; drive01 launched with explicit integration base, no-publish-intent, all gates and strict receipt flags. No direct push/merge.

Native run01M742WNFD39GHGY0W15KQ0CPP owns the branch; intent/rebase completed, review running. Initial receipt binds submitted2516d886c01346cb482e46919c3e6bedcaa67ed4 and intent digest72ad35465b99eb53b09e91ee2fe0dce061c47be170b5256a98a8445cb189edf9. No local tracked edits or commits while active.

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
