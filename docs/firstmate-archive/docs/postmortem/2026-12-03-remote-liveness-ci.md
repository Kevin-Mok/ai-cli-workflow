# Remote liveness CI timeout

Reproduce the portable serial shard 5 watcher timeout, identify its cause, and verify a minimal repair without changing coverage or gates.

## Symptom and status

Hosted run 47229536188 passes the earlier remote lifecycle assertions, then fails because the watcher does not exit on its auto-relaunch wake within the fixture's 30-second bound.
The subsequent cleanup reports a nonempty temporary directory.
Focused counterfactual verification identifies a too-short fixture deadline; the resolution and subsequently supplied full-suite evidence are recorded below.

## Investigation

The read-only incident lookup for `remote secondmate lifecycle timeout` returned no directly applicable remedy.
The helper rejected its documented `--compact` option; the plain search succeeded.
The worktree has no `.agent/PLANS.md` or `tasks/` directory, so the existing `plans/github-ci-baseline.md` remains the active plan.
The exact failing sequence starts a dedicated watcher, probes a dead remote endpoint, relaunches it, queues one durable wake, and expects watcher exit.
Next: reproduce the current fixture with retained worktree-local diagnostics before selecting a correction.
External knowledge registration is excluded by the explicit worktree-only boundary.

The first local run stopped before the hosted failure: the remote child's clean environment drops the test bypass, and its inherited working directory identifies this gate worktree.
The guard correctly refuses the simulated remote launch.
Verification will use an ephemeral standalone Git snapshot inside the worktree, representing the ordinary hosted checkout without modifying or weakening the production guard.
A read-only lookup also attempted an absent `fm-remote-spawn.sh`; remote launch is owned by the existing spawn and remote-job scripts, not that nonexistent path.

The first standalone snapshot retry retained the refusal because fake SSH explicitly changes into `TMP_ROOT`, whose outer temporary-directory ancestry still belonged to the gate repository.
The corrected verification setup places TMPDIR inside the standalone snapshot as well as running from it; the source and remote working directories then have ordinary Git ancestry.
The in-progress redundant retry was stopped through its owned test cleanup.

## Invariant and bounded repair

A lifecycle fixture must allow a successful remote relaunch within its configured operation budget before declaring its wake absent.
The affected sequence is watcher startup, remote endpoint probe, uncontended relaunch lock, the existing 120-second bounded spawn, durable wake publication, and watcher exit.
There is one watcher-exit wait in this fixture; the sibling unreachable-host leg intentionally asserts continued liveness rather than successful completion.
The other blocked-call waits test arrival at an intermediate marker, not completion of a full watcher relaunch.

The repair replaces the 1500-iteration, nominal 30-second wait with an elapsed 150-second deadline and prints the existing watcher output on expiry.
No production timeout or gate changes.
Retracing after the edit: ordinary successful spawn returns to the liveness tick, publishes one durable wake, and exits; all following wake, ledger, route, and live-endpoint assertions still run.
A failed or timed-out spawn still fails those unchanged outcome assertions; a stuck watcher still reaches the finite deadline and existing cleanup.
The unreachable-host leg retains its independent no-relaunch and no-further-write assertions.
The removed counter has no remaining consumers; no helper, parameter, or caller became unreachable.

Focused verification so far: Bash syntax parsing and pinned ShellCheck 0.11.0 with extended analysis pass for the edited fixture.
An independent read-only review found no unreachable counter consumers or changed success, failure, cleanup, or unreachable-host assertions.
The documentation inventory consumer currently rejects the new report as untracked; the outer executor must rerun it after recording the report with its inventory entry.
The read-only postmortem knowledge check reports the incident as new; its external knowledge directory remains outside the permitted write boundary.

The standalone original-fixture run then reached the negative checkout test after roughly 11 minutes and stopped before the watcher assertion.
Its deliberately nongit `not-a-checkout` directory inherited the snapshot repository, so the control plane correctly refused an ambiguous nested checkout instead of emitting the expected no-checkout diagnostic.
This is another local temporary-directory ancestry difference from hosted `/tmp`, not evidence of interference between fixtures or of the watcher defect.
The verification fixture needs a nongit discovery boundary at its scratch root while preserving the real Git repositories nested beneath it.
The hosted job remains the original failing-watcher evidence; no local watcher reproduction is claimed from this stopped run.

The full fixed-fixture attempt stopped earlier at `remote spawn inheritance never reached its blocked remote call`, before executing the changed watcher wait.
Its existing 60-second marker bound remains unchanged; that result does not establish a failure or success of this repair.
There is no evidence that the scratch Git boundary caused that delay, so no such cause is claimed.
To avoid repeating unrelated long tails, focused verification will execute the original setup, real remote seed and launch, then the unchanged dead-endpoint watcher and unreachable-host assertions in an ignored temporary harness.
This targeted result must be reported separately from a full-suite result.

## Resolution and verification

The focused executable fixture preserves the original seed, initial spawn, dead-endpoint recovery, and unreachable-host assertions, adding only a one-shot 45-second fake-SSH launch delay during watcher recovery.
Both variants run against real production entrypoints in independent standalone snapshots inside this worktree with scratch directories inside those snapshots.
The old 1500-by-20ms wait fails at the exact hosted assertion after seed and initial spawn pass (`state/ci-repair/red-watcher-30s.log`).
The repaired wait passes all four focused scenarios with exit status 0 (`state/ci-repair/remote-green-focused.log`), and the test cleanup removes its fixture root and processes.
The durable ledger records the relaunch attempt at 00:33:45 UTC and successful completion at 00:35:07 UTC, an 82-second operation within the existing 120-second production spawn budget.
The timing observer first noticed the active watcher at 00:34:19 UTC and saw its wake at 00:35:08 UTC; that 49-second observation interval is not the complete recovery duration.
The captured output is exactly one `check: secondmate ios auto-relaunched after remote endpoint dead on its configured host (host=remote-mac)` line.
The unchanged assertions also establish the durable queue row, relaunched ledger, fresh endpoint, pinned remote route, live endpoint classification, and no failure over or continued writes after stopping an unreachable-host watcher.
Timing, output, error, and ledger evidence are retained under ignored `state/ci-repair/remote-watcher-*` files.

The root cause is a fixture completion deadline shorter than a permitted successful remote operation, not a missing production wake.
The repair changes only the fixture wait and failure diagnostics; production behavior, coverage, gates, and other deadlines are unchanged.
The full local suite did not complete in this turn, for the earlier environment/timing failures recorded above; the focused pass does not claim full-suite or hosted CI success.
No commit, push, pipeline control, production service, credentials, or out-of-worktree source changes were performed.

## Resumed CI repair: exact reviewed candidate

At resume, HEAD was exactly `129ee703e431ba003cec515e37f81bc88ed15459` and the unfinished worker had left a 180-second draft plus this incident, its inventory entry, and plan updates.
The user-selected candidate supersedes that draft with a 150-second elapsed deadline and the same timeout diagnostics.
After confirming that the existing test changes were exactly the inspected draft, the fixture was restored to its HEAD bytes solely to run `git apply --check` and `git apply` on `/tmp/fmwatch.LoHHF8Yb/fix.diff`.
Both operations succeeded; the resulting one-file diff is the exact reviewed candidate.

The supplied prior-worker receipts were read during this resume, rather than rerunning long suites.
`/tmp/fmwatch.LoHHF8Yb/RESULTS.md` records real uutils 0.10.0 and independent old/new focused runs: the original fixture fails at +40 seconds, while the 150-second fixture passes with dispatch at +75 seconds and one wake at +84 seconds.
`exact.log` records the unmodified full suite reproducing the hosted watcher failure without an injected delay.
`slow.log` records all 31 full lifecycle checks passing and `ALL TESTS PASSED`, including unreachable-host preservation and final retirement.
`slow.timing` records watcher start 1796343826, launch arrival 1796343873 (+47 seconds), and dispatch 1796343901 (+75 seconds).
`slow.watch-liveness.out` contains exactly one auto-relaunch wake; the receipt summary records wake publication at +84 seconds.
These are attributed earlier execution results, not fresh behavioral runs by this resumed CI worker.
They supplement the earlier four-scenario focused pass and 82-second durable-ledger recovery recorded above.

Before fresh verification, the repaired sequence was retraced from the dedicated watcher launch through its unchanged shared liveness probe, bounded spawn, durable wake, exit, and all subsequent assertions.
The successful path now observes completion through 150 elapsed seconds; nonzero exit still fails, missing or duplicate wake still fails, and deadline expiry still kills the owned watcher and enters fixture cleanup after showing captured diagnostics.
The unreachable-host watcher remains independently stopped and checked for no wake, relaunch, route change, or further writes.
Only this top-level fixture wait changed; there are no function callers, counter consumers, aliases, or helpers made unreachable.
Production scripts, the 120-second runtime budget, hosted gates, assertions, and existing commits are unchanged.

External postmortem ledger registration remains excluded by the worktree-only boundary at `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/`.
The outer executor owns commit, push, and the complete hosted rerun; no hosted pass is claimed here.

Fresh checks in the resumed turn: `bash -n tests/fm-remote-secondmate-lifecycle-e2e.test.sh`, `git diff --check`, and `bash bin/fm-lint.sh tests/fm-remote-secondmate-lifecycle-e2e.test.sh` each exited 0.
The lint owner confirmed pinned ShellCheck 0.11.0 with full extended analysis.
An additional artifact check confirmed the complete resulting fixture diff hunk equals the reviewed `fix.diff`; this is patch identity evidence, not a behavioral test.
No long suites were restarted, and no commit, push, approval, or pipeline operation was performed.
