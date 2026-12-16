# Repair the GitHub CI baseline

Restore the behavioral checks in the private Firstmate repository by reproducing the failed paths, fixing their causes, and verifying the repairs locally.
Use a dedicated branch based on private `main` so the Discord bridge pull request can retain its own validation run.

## Scope

- Restore the TypeScript prerequisite and exercise Pi behavior with a valid native fixture.
- Investigate and fix failed watcher, wake queue, fleet ledger, and contribution delivery assertions.
- Investigate and fix remote sequence allocation, secondmate inheritance, and concurrent Herdr recovery.
- Retain the existing test assertions, timeouts, and required-check policy unless a concrete reproduction shows that a fixture or limit is wrong.
- Native macOS verification remains unrun; the original job was cancelled before any recorded step and supplies no code diagnosis.
  Follow the current [gate-default policy](../docs/configuration.md#gate-defaults-no-mistakesyaml) for required local validation.
- Use the repository’s no-mistakes delivery path for the CI repair branch. Track the Discord bridge attestation separately.

## Progress

- [x] Confirm the failing job and test names from the completed GitHub run.
- [x] Start from private `main` in a clean isolated worktree.
- [x] Reproduce the failed paths and verify the affected assertions locally.
- [x] Run focused regressions, workflow and shell lint, documentation checks, and the staged privacy check.
- [ ] Pass the required affected local checks for the exact candidate and base before push and finish the local-only validation path.

## Evidence and risk

The baseline exposed ten failed test scripts across seven behavioral jobs. Nine also failed in earlier runs on main.

| Area | What failed on the baseline | Verification |
| --- | --- | --- |
| Pi | The runner lacked `tsc`. Installing it exposed an upstream declaration change, and a Calm fixture lacked state that native Pi now reads. | Match the hosted Pi and Node versions, run the actual strict typecheck, and exercise the Calm fixture. |
| Watcher and wake delivery | The runner’s timeout tool could end a quiet checkpoint with exit 137. Its `env` could also reopen closed stdout and make an undeliverable wake appear written. | Reproduce both utility behaviors and verify quiet timeout, durable queue retention, and no duplicate notification. |
| Sequence allocation | Under contention the runner’s `mkdir` could return success to both the creator and a second caller. | Reproduce with the actual utility and check that the allocator yields distinct claims. |
| Herdr | The concurrent presentation fixture used fail-closed mode when it was testing serialized recovery. | Exercise the explicit wait mode while retaining separate assertions for default refusal. |

The Herdr repair exercises the existing bounded wait option and retains a separate default-refusal assertion.
The remote fixture’s 30-second guard could expire before the worker reached the deliberately blocked write. It now uses a 60-second elapsed bound with diagnostics and keeps the same marker and assertions.
Inspect whether safe upstream fixes apply individually. Importing public main wholesale would also bring unrelated history and a separate privacy admission decision.

Four edited files contained existing synthetic values that lost their byte-specific privacy approvals when the files changed.
Use reserved fixture domains and credentials, and generate the canonical import line for comparison without changing its bytes.

## Verification

- Hosted-version Pi and TypeScript tests pass without capability skips.
- Watcher checkpoint and fleet-ledger suites pass with Rust coreutils. Closed-output, delivery, and contribution assertions pass in their targeted reproductions.
- The remote sequence suite passes with the affected `mkdir`. Remote inheritance reaches the formerly timed-out handshake. The real Herdr test passes concurrent recovery and the independent default-refusal assertion.
- Workflow validation, source-aware shell lint, shard coverage, documentation inventory, and staged privacy pass.
  Required validation follows the current [gate-default policy](../docs/configuration.md#gate-defaults-no-mistakesyaml).

The focused evidence does not substitute for full runs of the longer suites, native macOS, or hosted checks.

## Targeted test-phase follow-up

- The reported supervisor handoff assertion reproduced on local Node 22.15.0.
  The dispatcher could not import its TypeScript module (`ERR_UNKNOWN_FILE_EXTENSION`), so the host passed the wake to main before running a branch.
  Running only `test_claude_stop_hook_restores_handoff_when_successor_closed_before_exit_to_main` with command-scoped `NODE_OPTIONS=--experimental-strip-types` passed, including the branch-outcome notification and rewake assertions.
  This establishes a local runtime prerequisite issue; no product or test change was needed for that reproduction.
- The earlier native Calm restored-session failure was subsequently reported passing by the outer executor with Node 24.22.3 and Pi 1.8.0, including the complete Calm suite (`pi-full.log`).
  The outer executor also reported the actual Claude hook handoff case passing on Node 24 (`hook.log`).
  These are attributed test-phase receipts, not checks rerun by the document phase.
- Prior-incident lookup for Pi restored-session and supervisor branch-outcome symptoms returned no applicable remedy; the focused reproduction supplied the diagnostic evidence.
- The outer executor subsequently reported the full remote lifecycle passing with real Rust coreutils (`full.log`) and concurrent recovery passing with Herdr 0.7.4 and Treehouse 2.0.1 (`herdr-final.log`), including cross-home recovery, default refusal, bounded opt-in waiting, and the isolated tripwire.
  The supplied receipt locations belong to the private validation evidence rather than operator documentation.
- The document phase confirmed that the only change from `4b0d8032d23345f9386ab295bd7d7c6aca31ea95` to `714893009ac2f60ca87bce7bdb5e146f319f2e9e` is this plan, so those reported exact-code receipts apply to the implementation at the target head.
  Native macOS and full hosted Actions remain pending; publication and other validation phases remain with the outer executor.

## Hosted CI follow-up

- [x] Inspect full failed-job output: earlier supervisor handoff cases pass; the first dialog-redelivery wake times out after progressively slower preceding cases.
- [x] Replace the sequence fixture command substitution's Bash-3.2-sensitive case grammar with an equivalent scalar comparison.
- [x] Reproduce completed-case process retention and repair the shared case boundary without increasing timeouts or weakening assertions.
- [x] Run focused behavior checks and script lint; return only the CI-phase result to the outer executor.

The sequence invariant holds in concurrent allocation, expiry, and false-success paths: only an actual new directory creation may allocate a sequence.
The changed shim still returns false success only for claim 1 and delegates all other arguments to the real mkdir.
The supervision invariant is that independent test cases must not retain active monitoring processes that consume later cases' bounded execution time.
The shared fixture lifecycle covers direct host starts, hook sessions, repeated parks, attached successors, and orphan engine children.
Incident lookup found no applicable existing remedy; the local report records diagnostic and verification limits.

The ordinary attended-routine case leaves a live watcher before the repair (the lifecycle reproducer fails after the case itself passes); it leaves no live watcher after per-case cleanup.
The previously failing dialog-redelivery case passes in isolation under Node 24.22.3.
The full remote-lane suite reports 13 passing assertions, and both modified scripts pass focused ShellCheck 0.11.0 with extended analysis.
All 75 supervision calls retain their original order and assertions.
The entire supervision suite passes all 75 cases with exit status 0 under Node 24.22.3, including the hosted failure, with those unchanged deadlines.
Native stock Bash is absent on PATH, so the macOS parse sweep remains pending hosted CI.
The new incident report has a maintainer-verification inventory entry; the inventory consumer requires the outer executor to record the new report before its tracked-file check can pass.
The read-only postmortem knowledge check reports the new report as unreviewed; updating `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` is deliberately excluded by the worktree-only boundary.

Fresh local verification: `bash tests/fm-supervision-host.test.sh` (75 passes, exit 0), `bash tests/fm-remote-transport-lanes.test.sh` (13 passes, exit 0), syntax parsing for both modified scripts (exit 0), and `bash bin/fm-lint.sh tests/fm-supervision-host.test.sh tests/fm-remote-transport-lanes.test.sh` (exit 0).
The supervision command used the supplied Node 24 installation ahead of PATH, and all tests used worktree-local TMPDIR.
Logs: `state/ci-repair/supervision-full.log`, `lanes.log`, `cleanup-red.log`, `cleanup-green.log`, and `lint.log`.
The invariant review traced ordinary success and failure through all 75 dispatch callers and confirmed that failed tests retain the EXIT cleanup path.
No product code, coverage, deadline, required check, or publication control changed.
No commit or push was performed; the outer executor owns recording and hosted verification.

Final incident SHA-256: `c39ad0deeb38a1329428ae7f5b00dddc6c7829124906d3c9083ac64563fad26b`; read-only knowledge check exits 1 (`new`), with external registration excluded by the workspace boundary.

## Portable serial shard 5 follow-up

- [x] Retrieve the complete run 47229536188 job log and identify the actual failed assertion.
- [x] Reproduce the watcher auto-relaunch timeout and distinguish slow valid work from missed delivery.
- [x] State the violated invariant, repair its shared boundary, and trace success and failure callers.
- [x] Run focused regressions and lint, then return the CI-phase structured result.

The failed assertion is the remote lifecycle watcher's 30-second exit wait, after all earlier remote provisioning, inheritance, and startup assertions pass.
The production relaunch itself has a 120-second default bound; a controlled 45-second launch delay reproduces the exact failure with the original wait and passes with the repaired elapsed deadline, preserving every wake assertion.
The investigation and local evidence belong to `docs/postmortem/2026-12-03-remote-liveness-ci.md` and ignored `state/ci-repair/` files.
No publication or pipeline-control operation is authorized in this phase.

The fixture now waits up to 150 elapsed seconds, allowing the existing 120-second spawn budget plus startup and remote probe time.
Focused RED fails at the exact original assertion; focused GREEN passes seed, initial launch, 82-second watcher recovery with one durable wake, and unreachable-host preservation.
Evidence: `state/ci-repair/red-watcher-30s.log`, `remote-green-focused.log`, and `remote-watcher-*` timing/output/ledger files.
Bash syntax, pinned ShellCheck 0.11.0 with extended analysis, and diff whitespace checks pass.
The full local suite stopped earlier at environment-sensitive checkout ancestry and an inheritance marker deadline; these attempts supply no full-suite verdict.
Hosted verification was pending at this stage and was later superseded by the local-only policy below.
The new incident and its inventory entry must be recorded together; the inventory consumer rejects the report while untracked, and external postmortem registration remains excluded by the worktree boundary.
No commit, push, or pipeline control was performed in this phase.

Previous-attempt incident SHA-256 (superseded by the resumed report below): `4fdb9717f4077b747cc7cf3d80437454bf9a413f0d6d80f98df32095853d6569`.
The read-only knowledge check exits 1 (`new`); updating `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` remains outside this phase's permitted write boundary.

### Resumed shard 5 repair

- [x] Confirm exact HEAD `129ee703e431ba003cec515e37f81bc88ed15459` and preserve the unfinished worker's documentation and inventory changes.
- [x] Replace the unfinished 180-second draft with the user-selected exact 150-second candidate using successful `git apply --check` and `git apply`.
- [x] Read the complete supplied `RESULTS.md`, `exact.log`, `slow.log`, and `slow.timing` in `/tmp/fmwatch.LoHHF8Yb/`.
- [x] Retrace normal success, bounded failure, durable delivery assertions, cleanup, and the independent unreachable-host leg before verification.
- Superseded hosted follow-up: delivery now follows the [gate-default policy](../docs/configuration.md#gate-defaults-no-mistakesyaml); keep the fixture, plan, incident and inventory together.

The supplied earlier-worker evidence establishes the unmodified full-suite reproduction under real uutils 0.10.0 with no injected delay, and all 31 lifecycle checks passing with the exact patch plus controlled slow dispatch.
The slow receipt records arrival at +47 seconds, dispatch at +75 seconds, and recovery wake at +84 seconds, including unreachable-host preservation and retirement.
This resume reuses those attributed receipts as explicitly requested; it does not claim to have rerun the behavioral suites.
The existing four-scenario focused pass and 82-second ledger evidence remain applicable supporting evidence.
The sole test repair is a 150-second elapsed completion bound with captured diagnostics on expiry; the production 120-second budget and every assertion and gate remain intact.
See `docs/postmortem/2026-12-03-remote-liveness-ci.md` for the complete incident and trace.

Fresh resumed checks: Bash syntax, diff whitespace, and the focused lint owner all exit 0; ShellCheck is pinned 0.11.0 with full extended analysis.
The complete fixture patch hunk also matches the reviewed candidate exactly.
Current incident SHA-256 for the still-outstanding external registration: `41c69f42acf7779510492a62090f781083f6738b51fc4d17f036c578f9f2539b`.
No long suite was restarted, and no commit, push, approval, or pipeline operation was performed.

## Herdr focus sampler and aggregate follow-up

- [x] Retrieve the exact failed Herdr job and the aggregate job's provider annotation.
- [x] Identify the observation-ordering invariant across Parts A, B, and C of the focus-flash fixture.
- [x] Reproduce the missing transport observation, repair the shared explicit-close boundary, and trace the failing and ordinary paths.
- [x] Verify the transport's output, status, and observation ordering; run focused syntax, lint, and diff checks.
- Superseded hosted follow-up: retain the repair and incident evidence; validation now follows the [gate-default policy](../docs/configuration.md#gate-defaults-no-mistakesyaml).

The real failed Herdr script is `tests/fm-backend-herdr-focus-flash-e2e.test.sh`, not the presentation recovery suite, which passed in the same job.
The asynchronous Part C sampler can miss the entire close-to-restore interval; both sampled adapter callers now also record focus at the shared test transport boundary immediately after explicit close.
Part A already observes that boundary directly, the pane-death mitigation retains its concurrent sampler, and all assertions remain intact.
The executable transport reproducer fails before the repair and passes afterward, including successful/failed close and ordinary-command output/status checks.
Fresh Bash syntax, pinned ShellCheck 0.11.0 with extended analysis, and diff checks pass.
Herdr is absent from PATH, so real-tool verification is blocked locally without an installation or tool search, both excluded by the workspace instructions.
This evidence establishes the deterministic fixture observation boundary, not a fresh real-Herdr pass.
Independent focused verification confirms all four checks exit 0.
The documentation inventory passes with 136 surfaces and 771 local links.
The read-only postmortem knowledge check reports this worktree report as new; external registration cannot be written within the permitted boundary.

The aggregate job never started: GitHub reports no steps, runner ID 0, and failed payments or a spending-limit restriction.
That finding requires no code fix; billing and the hosted rerun remain outside this phase.
The existing CI portability incident records the lookup, causal trace, evidence, and limits.
No product code, timeout, coverage, gate, service, credentials, memory files, publication, or pipeline controls changed.
No commit or push was performed.

## Serial 4 measured repacking

- [x] Inspect three hosted serial-4 logs and successful per-script markers.
- [x] Reproduce the overpacked measured workload through executable shard listings before changing hints.
- [x] Refresh only session-start and remote-reply hints to their three-run successful maxima, retaining nine shards and every gate.
- [x] Run focused and runner regressions, lint, coverage, and documentation checks; record the unrelated ancestry failure below.
- Outer executor: record the related implementation, test, docs, plan and incident together; validation follows the [gate-default policy](../docs/configuration.md#gate-defaults-no-mistakesyaml).

The behavioral RED reports 1774601 ms of successful observed work in shard 4 against the existing 1200000 ms packing target.
The table is the shared boundary for all nine assignments and lane/family/changed/explicit scheduling; the fix changes inputs only, leaving ordinary successful and failing callers reachable with unchanged semantics.
Three-run measurements and source provenance are in docs/fm-test-portable-shards.md; raw logs are in ignored state/ci-repair/repack/.
No pipeline, publication, service, credential, memory-file, or external configuration operation is part of this phase.

Fresh verification: measured-work RED fails at 1774601 ms; GREEN passes all nine shards.
Coverage exits 0 with 254 total scripts, 214 serial scripts, nine serial shards, and serial_max_ms=1105626 below serial_budget_ms=1200000.
Pinned ShellCheck 0.11.0 with full extended analysis, documentation inventory (136 surfaces, 771 links), and diff checks pass.
The stable-file runner suite passes new repacking, complete/disjoint partition, exact budget, overflow refusal and serial-concurrency refusal checks, then fails the unchanged ancestry fixture's literal PPID-1 requirement under the proven-family execution case.
The ancestry fixture is unchanged against the supplied base, and weight/listing changes do not alter process creation or adoption; this failure does not justify expanding the selected packing repair.
The first invocation was invalidated by a concurrent test-file edit; its log is retained separately rather than counted as a regression verdict.
Full runner-suite success and hosted timing improvement are not claimed.
The external incident knowledge check exits 1 (`new`); registration under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ remains excluded by the worktree boundary.
No commit, push, or pipeline control was performed; the outer executor owns those operations.

An independent real fork probe records `grandchild_ppid_after_intermediate_exit=2342` in state/ci-repair/repack/orphan-probe.log, confirming this environment adopts orphans under a non-init parent independently of repository code.

## Permanent local validation and exact Herdr focus follow-up

- [x] Confirm clean HEAD `31fb6260da861c51e7e94a5187b3cfe43664f168`, one commit ahead, before edits.
- [x] Apply the exact previously exercised focus candidate after `git apply --check`.
- [x] Require a readable exact spacer workspace and tab on defective releases, retaining final-anchor, promotion and version-floor guards.
- [x] Set the private repository's trusted zero-check policy and document explicit local-only run selection in the gate-default owner.
- [ ] Outer executor: run canonical changed lint, the coverage guard and `bin/fm-test-run.sh --changed --base <base>` for the exact candidate and base before push; complete local-only validation.

The user explicitly selected permanent local validation for private `Kevin-Mok/firstmate`.
The outer executor disabled GitHub Actions repo-wide and verified the live repository setting `enabled=false`; this phase changes no external setting.
The prior hosted stage was explicitly skipped with user authority and guarded custody was recovered; neither that skip nor billing failures constitute a pass.
The gate-default owner in `docs/configuration.md` explains trusted `no_ci` semantics and explicit `--skip ci` for new local-only runs.

The applied candidate exactly matches `/tmp/fhpfix.xJsuDW/fix.diff`.
Previously recorded real pinned Herdr 0.7.4 protocol 16 evidence in `/tmp/fhpfix.xJsuDW/positive.log` passes with four exact spacer samples and unchanged default session.
The companion `assertions.log` rejects unreadable-only and wrong-tab observations, accepts the exact spacer, and retains focus-preserving and final-anchor rejection behavior.
These are reused exact-candidate receipts, not freshly rerun live suites.
Commit `31fb6260` already retains maxima 874162 and 297398, 214 serial scripts, nine shards and the 30-minute cap; this follow-up preserves that repair.
Native macOS and hosted PR attestation remain unrun.
No commit, push, merge or pipeline operation is performed in this phase.

Fresh focused verification in this phase: Bash parse exit 0, canonical focused lint exit 0 with pinned ShellCheck 0.11.0 and full extended analysis, documentation inventory exit 0 (136 surfaces, 771 local links), and `git diff --check` exit 0.
Byte-for-byte comparison confirms the fixture diff equals the supplied exercised candidate.
The read-only learning check exits 1 (`changed`) for incident SHA-256 `dc168d3f09d5cde67ed05a02726ddddd6ee9c48e1b3ccdbceeda2bbfceee61b7`; updating the external tracked ledger and finding remains with the outer executor because that path is outside this worker's permitted scope.

The latest user instruction supersedes the full 17-job prerequisite with required affected local checks for the exact candidate and base.
Canonical changed lint, the coverage guard and `bin/fm-test-run.sh --changed --base <base>` remain pending before push; the full 17-job matrix is optional.
GitHub Actions remains disabled, and the trusted `no_ci` policy remains in place.

## Changed-test plan mapping repair

- [x] Reproduce the exact-base changed-test command failing before suite execution on the tracked plan.
- [x] Add an executable selection regression and observe its expected failure.
- [x] Classify plans with ordinary documentation without expanding behavior-test selection.
- [x] Verify the focused regression and exact-base affected selection; record execution limits.

This test-phase repair changes only path classification and its regression.
The existing CI portability incident owns the diagnosis and verification record.
Lint, publication, CI, and pipeline control remain with the outer executor.

Fresh checks: plan-selection and existing dependency/unmapped-source regressions pass; exact-base changed-test listing exits 0 with 138 scripts.
That broad selection was not executed in this focused fix turn; ordinary affected-run execution remains unverified here.
No full-suite or lint pass is claimed.
The disposable mixed plan/test execution probe also reports `FM_TEST_SUMMARY total=1 failed=0` after selecting only the changed test; temporary artifacts were removed.

## Proven-family fixture portability repair

- [x] Reproduce the exact proven-family integration case before editing its fixture.
- [x] Remove the fixture's host-specific PID-1 adoption requirement while preserving ancestry and ownership assertions.
- [x] Rerun only the same focused integration check and remove temporary artifacts.

The initial runner walk was stopped after packing checks; a temporary driver then executed only `test_jobs_admits_a_concurrent_safe_family` from the existing test definitions.
Focused RED reports two scripts with one failure at the literal PPID-1 assertion.
The fixture now requires a positive numeric adopting parent different from the daemon; unchanged phase assertions verify the broken ancestry and the live owner's lock.
The existing CI portability incident records cause, lookup and verification limits.
Production code, timeouts, lint, broad suite execution, publication and pipeline controls are outside this repair.
Fresh focused GREEN exits 0, proving both admitted scripts green plus the original worker-cap and external-collision refusal cases.
All six recycled-chain ownership phases remain intact and pass through the nested ancestry suite.
Temporary drivers and test data are removed; full runner-suite and live-Herdr results are not claimed.
External postmortem hash/learning registration remains outstanding because its tracked directory is outside the allowed worktree.
The read-only targeted learning check exits 1 (`new`) for report SHA-256 `b128bc600f7c44e18cdfdfb3fc1998833d245dd529e077a15208aecebc6193db`; no external memory files were modified.

## Narrow plan mapping and supplied focus receipt follow-up

- [x] Apply the supplied executable Markdown add/edit/delete and unmapped-code regression after a test-only patch check.
- [x] Observe focused RED: `plans/unmapped.sh` is incorrectly accepted with exit 0 instead of 2.
- [x] Narrow only the documentation mapping from `plans/*` to `plans/*.md` and preserve the existing ancestry repair.
- [x] Attest the exact supplied native Herdr fixture blob, four spacer samples, assertion counterexamples and unchanged default-session snapshots.
- [x] Rerun the focused selection checks, record results and remove disposable fixtures.

The matching CI portability incident records the evidence and prior-incident lookup.
Herdr receipts are historical native-tool evidence independently read in this turn; no operator session is accessed.
The exact affected Linux execution remains an independent outer-executor check before push.
No lint, static analysis, full suite, hosted Actions or pipeline control is authorized in this phase.
External postmortem registration remains outside the permitted write boundary.

Fresh focused GREEN exits 0 for `test_changed_dependency_selection_and_unmapped_failure` and `test_changed_plans_preserve_behavior_selection`.
Markdown add/edit/delete selects no behavior tests, executable plan code and other unmapped live source refuse with exit 2, and mixed plan/test changes select exactly the changed test.
Exact-base changed-test listing exits 0 with 138 scripts; that selection was not executed here.
Evidence is retained in ignored `state/plan-map-red.log`, `state/plan-map-green.log` and `state/plan-map-selection.log`; disposable drivers and fixture repositories were removed.
The read-only postmortem learning check exits 1 (`new`) for incident SHA-256 `b0ebcc8c03109e9932fb630d918bf798e53580d6645e6bbb795453a32f0d41f4`; registration and reusable-learning review remain with the outer executor.

## Contributor examples and publication

- [x] Compare the exact privacy results before and after the documentation stage.
- [x] Preserve the earlier validation commits and clarify the GitHub remote examples and Claude file import.
- [ ] Require the affected Linux verification for the final candidate and check the private remote head.

The exact scanner accepted `4aa13da9` and flagged the existing SSH examples and import shorthand in the changed contributor guide at `9150970d`.
The disposable push check was stopped before publication and the guarded recovery returned all pipeline commits.
The HTTPS examples preserve the setup sequence. The description of the Claude file import matches the existing pointer.

## Real Pi exit fixture

- [x] Reproduce the unsent `/quit` on the pinned Linux image and capture the retained draft.
- [x] Wait for Pi's rendered readiness status and submit the confirmed draft through separate Herdr input calls.
- [x] Verify normal and delayed startup against the same `/quit`, SIGKILL, leftover shell, and live sibling assertions.

The old fixture failed four isolated runs. The captured failing screen showed `/quit` still in the Pi editor with startup reported in progress.
Readiness alone passed once and then reproduced the remaining submit failure.
The combined fixture passed three disposable Docker runs, and a separate real Herdr run passed with an eight-second delay in Pi initialization.
The affected Linux push check runs again on the final commit.
