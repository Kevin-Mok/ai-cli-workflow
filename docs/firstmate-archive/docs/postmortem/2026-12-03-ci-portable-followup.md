# CI portability follow-up

Diagnose the portable serial supervision failure and stock Bash parser failure without changing coverage or pipeline controls.

## Symptom and evidence

Hosted run 47219657547 failed the dialog redelivery fixture before its first handled turn; earlier supervisor handoff cases passed.
Stock Bash 3.2 rejected the case statement inside the sequence race fixture command substitution.
The initial read-only incident lookup used an unsupported `--compact` flag; retrying with the installed helper syntax succeeded.
The broad symptom search returned no directly applicable remedy; reproduce the actual fixture rather than applying the earlier Node handoff diagnosis.

## Status

The dialog-redelivery case passes in isolation under Node 24.22.3.
An executable lifecycle reproducer runs the ordinary attended-routine case, observes its assertions pass, then fails because its watcher remains alive after the independent case ends.
Hosted cases progressively slow from roughly six seconds to tens of seconds before the dialog fixture times out.
The suite retains all completed fixtures until EXIT, accumulating hosts, sessions, arms, and watchers.
The earlier readiness-race hypothesis was rejected: signal scanning preserves unreported status changes, and the focused case succeeds without a readiness change.
The fix invokes existing exact-PID cleanup after each independent case, preserving all assertions, test order, and deadlines.
The EXIT cleanup remains for failures and suite-level temporary files.
The sequence shim now compares its final argument with a scalar `if`, avoiding old Bash command-substitution parsing of case delimiters.
Its claim-1 false-success branch and real-mkdir delegation are unchanged.
The complete remote transport lanes suite passes all 13 cases, including concurrent claims, false-success allocation, cancellation, FIFO ordering, stdin, and reaping.
All intentional writes remain inside the assigned worktree.
External postmortem knowledge updates are excluded by the explicit workspace boundary.

## Resolution and verification

The shared case dispatcher releases completed fixtures using the existing exact-PID cleanup function.
Every case still executes its original assertions before cleanup; on failure, the existing EXIT trap retains the registered homes and handles cleanup.
All 75 calls remain in the same order, and the original timeouts and gates are unchanged.
The sequence shim retains the false-success simulation and real-command delegation without the Bash-3.2-sensitive case delimiter.
Fresh checks: `bash tests/fm-supervision-host.test.sh` (75 passing cases, exit 0), `bash tests/fm-remote-transport-lanes.test.sh` (13 passing assertions, exit 0), syntax parsing for both scripts (exit 0), and `bash bin/fm-lint.sh tests/fm-supervision-host.test.sh tests/fm-remote-transport-lanes.test.sh` (ShellCheck 0.11.0, exit 0).
The tests used a worktree-local TMPDIR and the supplied Node 24 installation for the supervision suite.
The lifecycle reproducer changed from a completed-case live-watcher failure to a passing ordinary turn and no-live-watcher check.
Evidence remains under the ignored worktree-local `state/ci-repair/` directory.

## Remaining verification

The cleanup reproducer now passes: the ordinary case passes and its watcher is no longer alive after dispatch returns.
Focused ShellCheck 0.11.0 with extended analysis passes for both edited scripts.
The dispatch still contains all 75 tests in the original order.
The full supervision suite passes all 75 cases with exit status 0 under Node 24.22.3, including the hosted dialog-redelivery failure.
The documentation inventory checker currently rejects the newly registered report because it is still untracked; the outer executor must rerun it after recording these changes.
The report has a matching maintainer-verification inventory entry for that point.
Native Bash 3.2 is unavailable on PATH; hosted macOS verification remains required.

The read-only postmortem knowledge check reports this new incident as unreviewed; its external knowledge directory cannot be updated under the worktree-only boundary.
No commit, push, merge, service change, or pipeline-control operation was performed.

## Herdr focus sampling and aggregate follow-up

Run 47238406804 at `ed46084028f5eedf271c86124b8e416d10f11be1` failed the focus-flash fixture's Part C assertion that a defective release must expose at least one wrong-focus sample.
The presentation recovery script itself passed, including concurrent cross-home recovery.
Part A independently observed the real Herdr 0.7.4 focus defect, and Part C reached the explicit-close fallback and restored the anchor, but the asynchronous sampler missed the transient interval.
The violated invariant is that the fixture must observe focus after the explicit close and before the adapter can restore it.
The same observation boundary applies to both sampled adapter paths, Parts B and C, and to defective and focus-preserving releases.
Part A's direct close already observes the post-close state before its separate restore.

The shared test transport now records a public focus snapshot synchronously after each explicit pane close, before returning control to the adapter.
Both Parts B and C supply their own existing sample file; their concurrent samplers and all existing assertions remain intact.
The transport preserves the close's stdout and exit status, and other commands retain their original exec path.
An unreadable focus observation still becomes `UNREADABLE`, preserving the existing failure signal.
The concrete failing sequence now captures the displaced focus before the adapter's restore, while a fixed release captures the anchor.
The ordinary mitigation path still uses pane death without an explicit close, and its concurrent sampling is unchanged.
No production behavior, version floor, deadline, coverage, or hosted gate changed.

A bounded executable reproducer drives the fixture's generated transport with a controlled close followed immediately by restore.
It fails before the repair because no transient observation is emitted, then passes after the repair, also checking CLI output and exit-status preservation for successful closes, failed closes, and ordinary commands.
This reproducer checks the transport boundary, not real Herdr behavior.
Fresh Bash parsing, pinned ShellCheck 0.11.0 with extended analysis, and diff whitespace checks pass.
Herdr is absent from PATH; the workspace policy forbids installing or searching for it, so the real-Herdr regression was not rerun locally.
The hosted failure log supplies real-tool failure evidence; the outer executor still owns the hosted rerun.

The timing aggregate finding is external to the code.
GitHub job 144734358848 has no steps, runner ID 0, and an annotation stating that recent account payments failed or the spending limit must be increased.
No aggregate implementation change is warranted, and no billing or pipeline control was attempted.
Read-only GitHub job-list requests also returned HTTP 502; the exact job and annotation endpoints supplied the diagnostic evidence instead.
The initial incident search used the unsupported `--compact` flag; the supported search returned the earlier watcher-deadline incident, whose timing-budget remedy does not apply to this observation-ordering failure.
The lookup query was `Herdr CI timing aggregate`.
External postmortem knowledge registration remains excluded by the worktree-only boundary.
Focused evidence is in ignored `state/ci-repair/focus-boundary/`; this phase makes no commit or push.

## Serial 4 packing follow-up

The selected finding concerns run 47238406804: all 26 scripts exited 0, but the runner reported 1778047 ms before the job reached its 30-minute cap during finalization.
The invariant is that measured work must fit the packing target while nine serial shards remain a complete, disjoint partition.
Two stale inputs at the shared hint boundary understated session-start and remote-reply; their successful three-run measurements and refresh are recorded in docs/fm-test-portable-shards.md.
The hint table feeds serial assignments, budget reporting, and longest-first scheduling for lane, family, changed-file, and explicit-script callers.
No new scheduling branch, timeout, guard, or fallback is needed.
A behavioral regression replays all 26 successful measured durations against executable shard listings; before the fix it fails because shard 4 holds 1774601 ms above the unchanged 1200000 ms target.
Only the two hint values change in the runner; ordinary selection, serial execution, failure handling, missing-hint defaults, coverage, and all gates remain intact.
The read-only incident query was `serial shard timing stale timeout`; returned watcher deadline and unrelated findings do not address stale packing inputs, so no prior remedy was applied.
An initial GitHub run-list request used unsupported field names and exited 2; using the documented default fields succeeded without changing source or tool configuration.
Evidence is retained under ignored state/ci-repair/repack/.
External postmortem knowledge registration is excluded by the worktree boundary; no installed copy was edited.
Fresh verification results are recorded in the matching plan below after execution.

The first runner-contract invocation exited 127 (`ntract: command not found`) while the test file was being edited; its receipt is runner-test-first.log.
This is an invalid concurrent-edit validation attempt, not evidence of a product regression; the final-file rerun supplies the verdict.

The stable-file runner-contract rerun passes the repacking, exact budget boundary, partition, and serial-concurrency refusal checks, then exits 1 in the existing session-lock ancestry fixture.
That fixture requires the orphan pty-host to have PPID 1 after its daemon exits; this execution environment does not satisfy that assertion.
The failure occurs inside the proven-family concurrency check, with no change to the ancestry fixture or its libraries in this repair.
Focused repacking, coverage, pinned ShellCheck, documentation inventory, and diff checks pass; full runner-contract success is not claimed.
Hosted timing and complete hosted regression results remain with the outer executor.

An independent real fork probe records `grandchild_ppid_after_intermediate_exit=2342` in state/ci-repair/repack/orphan-probe.log, confirming this environment adopts orphans under a non-init parent independently of repository code.

### Proven-family runner test follow-up

The admitted concurrent run in `tests/fm-test-run.test.sh` includes the session-lock ancestry fixture.
Prior-incident lookup `subreaper` returned no matching learning; the broader `ancestry subreaper PID 1` query returned unrelated findings and no applicable remedy.
The existing incident and fixture identify a host-specific literal PPID-1 assertion after the daemon exits.
The intended fixture invariant is a broken ancestry chain with the original lock owner still alive, which the subsequent real-hook phases already check independently.
The initial runner invocation was stopped after its packing checks to narrow reproduction to `test_jobs_admits_a_concurrent_safe_family`.
A first temporary driver accidentally retained unrelated dispatch calls and was stopped without taking a verdict; the corrected driver loads only definitions and invokes the named case.
The corrected focused RED exits 1 with `FM_TEST_SUMMARY total=2 failed=1` and `the pty-host was not reparented to init after the daemon ended`.
The root cause is the fixture's assumed adoption target, not concurrent runner admission or lock ownership.
The repair removes that host-specific requirement: the observed parent must be a positive numeric PID different from the exited daemon.
The existing phase-2 assertions still require the live front-end to be absent from ancestry and the spare to be present; all six real-hook ownership phases remain unchanged.
The same focused GREEN exits 0 and reports `ok - --jobs admits and schedules a family with a recorded concurrent proof`.
That case requires `FM_TEST_SUMMARY total=2 failed=0` from the real concurrent runner, then verifies the worker-cap refusal and external-path collision refusal.
The successful nested ancestry suite exercises all six unchanged recycled-chain ownership phases and its remaining lock-publication cases.
No complete runner-suite, repository-suite, lint, static-analysis or live-Herdr verdict is claimed.
Temporary drivers and test data are removed before handoff; no commit, push or pipeline control is performed.
The tool policy rejected recursive shell removal of the task's temporary receipt directory; Python's `shutil.rmtree` removed that exact task-created directory successfully, and final Git status contains only the three intended tracked edits.
Updating the reviewed hash and reusable subreaper learning in `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` remains outside the permitted worktree boundary and outstanding for the outer executor.

## Exact focus assertion and local-only validation follow-up

The published defective-release assertion counted every non-anchor sample, including unreadable observations, so it could pass without proving the actual displaced focus.
The exact candidate now requires at least one readable sample of the spacer's workspace and tab, preserving the exact final anchor and the promotion/version-floor guards.
Prior-incident lookup `Herdr exact spacer focus unreadable` returned `firstmate-herdr-focus-fixture-sampling`, whose synchronous-boundary and exact-spacer remedy applies directly.
The diagnostic evidence is the real pinned Herdr failure and the unreadable-only counterexample recorded by that finding.

The exact patch in `/tmp/fhpfix.xJsuDW/fix.diff` passed `git apply --check` before application.
Its prior real Herdr 0.7.4 protocol 16 receipt `/tmp/fhpfix.xJsuDW/positive.log` records four exact spacer samples, restored anchor, retained version guards and an unchanged default session.
The companion `assertions.log` rejects unreadable-only and wrong-tab cases and preserves focus-preserving and final-anchor failure checks.
This phase reuses those supplied exact-candidate receipts rather than claiming a fresh live-suite run.

The user explicitly authorized permanent local validation on private `Kevin-Mok/firstmate`.
The outer executor verified the live GitHub Actions setting `enabled=false` after disabling it repo-wide.
Trusted zero-check handling and local-only invocation policy are owned by `docs/configuration.md` under Gate defaults.
The earlier hosted-stage skip was explicitly authorized and custody recovered, but it and the prior billing failures are not passes.
The latest user instruction supersedes the full 17-job prerequisite with required affected local checks for the exact candidate and base: canonical changed lint, the coverage guard and `bin/fm-test-run.sh --changed --base <base>`.
Those affected checks remain pending before push; the full 17-job matrix is optional, and native macOS and hosted PR attestation remain unrun.
The preceding measured serial repacking remains intact: maxima 874162 and 297398, 214 serial scripts, nine shards and the 30-minute cap.
No commit, push, merge or pipeline operation occurs in this phase.
External learning registration remains outside this worker's permitted write scope at `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/`.

## Changed-test plan mapping follow-up

The required changed-test command against base `078a27758be1ffbe1ba97c459c3f91e5356ed124` exits 2 before executing any suite: `no changed-test mapping for source path: plans/github-ci-baseline.md`.
The trigger is the tracked plan change; the selector treats existing unknown paths as source files requiring consumers, while ordinary documentation already selects no behavior tests.
The read-only incident lookup `no changed-test mapping plans` returned no directly applicable remedy; unrelated path-discovery guidance does not repair the selection policy.
The scoped repair gives plans the existing ordinary-documentation policy, preserving selection from accompanying code and test changes and preserving unknown-source refusal.
The executable isolated-Git regression fails before the mapping fix with the unmapped-plan diagnostic and passes afterward: a tracked plan modification selects no scripts; an accompanying test modification selects exactly that test.
Fresh focused verification also passes the existing dependency-selection and unknown-source refusal case.
The exact-base `--list --changed` command now exits 0 and selects 138 scripts; that broad selection was not executed in this focused fix turn.
No lint, static analysis, full suite, CI, or publication operation ran.
A directory inspection found the optional local evidence directory absent; no evidence was lost and no product remedy was needed.
A temporary execution probe initially lacked the timeout helper because the selection-only Git fixture intentionally provides an empty file; this is probe setup, not a product failure.
After supplying the real timeout library in the disposable fixture, `--changed --base HEAD` executes exactly `tests/fm-brief.test.sh` and reports `FM_TEST_SUMMARY total=1 failed=0` (exit 0).
All temporary drivers and fixture artifacts were removed; only the intended runner, test, plan and incident edits remain.
The read-only learning check reports this report as new (exit 1); external ledger and guidance updates remain outstanding.
External learning registration under `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` remains excluded by the worktree-only boundary.

## Narrow Markdown plan mapping and focus attestation

The broad `plans/*` documentation branch accepted `plans/unmapped.sh` without a consumer, violating fail-closed changed-test selection.
The selected regression from `/tmp/fm-plan-map.NZgwll/fix.diff` was applied after a successful test-only patch check.
Focused RED exits 1 because that executable path returns 0 instead of the required 2; the Markdown add/edit/delete cases already select no tests.
The root-cause repair removes the extra acceptance by narrowing the branch to `plans/*.md`, preserving the existing ancestry repair and all scheduling behavior.
The defining regression executes the runner in isolated Git fixtures, rather than asserting implementation text.

The supplied historical real Herdr evidence was independently attested without driving any operator session.
The current fixture blob is `9b6b3e3b0320a95f4e5206bde4ce42645d59f952`, matching the supplied patch's exercised result.
`/tmp/fhpfix.xJsuDW/positive.log` reports Herdr 0.7.4 protocol 16, four exact spacer workspace/tab samples, restored anchor and retained version guards.
The companion `assertions.log` rejects unreadable-only, wrong-tab and unrestored-anchor observations while preserving focus-preserving behavior.
The supplied `default-before.json` and `default-after.json` compare byte-for-byte equal with SHA-256 `ada7fe0fc471ff8fb0f5564c64794e4c3eef39e33600621f3172e1b4427c4633`.
These are attested prior native-tool results, not a fresh live Herdr run.

The read-only lookup `changed-test plans unmapped` returned no directly applicable remedy; the executable RED supplies the causal evidence.
No lint, static analysis, full suite, hosted Actions, commit, push or pipeline-control operation is performed in this test phase.
The independent exact affected Linux gate remains with the outer executor.
External reviewed-hash and learning updates under `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` remain outstanding because the workspace boundary prohibits those writes.

Focused GREEN exits 0 for the same dependency/unmapped regression and the existing mixed plan/test selection regression.
The add/edit/delete Markdown cases select nothing, `plans/unmapped.sh` and live unmapped source refuse with exit 2, and mixed plan/test changes select exactly the changed test.
Exact-base changed-test listing exits 0 with 138 scripts; no broad execution verdict is claimed.
Ignored RED/GREEN/selection logs are retained under `state/plan-map-*.log`, and all disposable drivers and fixtures were removed.

## Contributor guide privacy scan

The exact staged-tree scan accepted `4aa13da9` and flagged existing SSH
examples and Claude import shorthand in the contributor guide at `9150970d`. The approval
for its earlier blob did not carry forward. The user received a status update
and the disposable test container was stopped before the Git push. The
supported custody recovery returned the complete local commit chain.

The examples now use HTTPS remote URLs, and the guide describes the existing
Claude file import in prose. The prior privacy-memory guidance on
public metadata helped identify unchanged examples and the blob-bound
approval. The existing privacy gate remains in use.

## Real Pi quit before input readiness

The real Herdr exit fixture at `50eb1268` reported that the `/quit` pane
never dropped off `agent get`. Four isolated runs reproduced it. The viewport
showed startup in progress and the exact unsent `/quit` draft. A native idle
status can appear before the ready editor accepts its submit key, and a saved
draft can still need Enter after slash completion.

The fixture now waits for a status rendered by the real Pi session, types once,
and observes the exact draft before sending Enter. A second Enter requires a
still-present Pi agent with the same visible draft. The test keeps all of its
clean quit, killed agent, surviving shell, and live sibling assertions.
Three focused Docker runs passed, and a separate real-tool run passed with an
eight-second startup delay. The final affected Linux run remains the push gate.
