# Private checkpoint hosted CI failure

The private checkpoint cannot be reported CI-ready while a hosted behavior shard has failed.
No-mistakes retains pipeline custody and waits for every same-head check before its CI repair decision.

PR https://github.com/Kevin-Mok/firstmate/pull/1, head875beae328ffeece843fa75a4d82f10b98c5eb88.
Workflow https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157, job Behavior portable serial2 (131486226852) reported completed/failure.
MacOS compatibility reported success; other jobs were still running at detection.
The initial failed-job log request was refused because the workflow is still running; hosted-serial2-failure.log preserves that exact API limitation, not raw test logs.
All-check envelopes and workflow snapshots remain private; retrieve actual logs after workflow completion through the pipeline.
Cause is not yet established; no baseline attribution or product-regression claim is made from the job conclusion alone.
Lookup before any remedial action: postmortem-memory search "Firstmate Behavior portable serial 2 hosted CI failure"; matches require applicability review and are not treated as a remedy.
No manual edit, rerun, skip, waiver, upgrade, abort/restart or merge was performed.
Pipeline alone owns any authorized CI fix; observer remains active for actual model/effort capture.
Status: unresolved hosted failure; await complete check set and the synchronous pipeline gate/outcome.
Canonical learning ledger/guidance writes remain outside worker scope and are outstanding with firstmate.

## Completed-job endpoint evidence

The supported GitHub jobs/131486226852/logs endpoint returned the complete job log while the overall workflow remained running.
The normalized log is hosted-serial2-log.txt, and exact failing assertions/end markers are retained in hosted-serial2-failure-extract.txt.
Observed failure: tests/fm-supervision-host.test.sh exits1 after "a routine outcome a drain could not print must follow on the next drain" misses "[seq1] demo: merged the docs fix" (see raw extract for exact spacing/value).
This identifies the failing assertion, not yet the causal defect or whether it is inherited/flaky; pipeline diagnosis is pending the complete check set.
No source action or workflow rerun followed.

## Additional hosted failure

Behavior portable parallel1 (job131486226630) completed/failure on the same875beae3head.
Its completed-job logs are hosted-parallel1-log.txt; exact end/summary markers are hosted-parallel1-failure-extract.txt.
Observed tests/fm-pi-primary-types.test.sh exit1,16ms; shard summary13tests/1failure,0gate-skips.
No source remedy, dependency upgrade, waiver or rerun was attempted.
The same no-mistakes drive was reattached after the normal8-minute hold elapsed; it still waits for all checks before repair.

The parallel1failure is an explicit prerequisite gate, not a TypeScript diagnostic: "skip: Pi extension typecheck prerequisite not found: tsc" followed by the runner's required-gate-skip refusal.
No typecheck pass or skip is claimed; exact log context precedes the16msexit marker.

## Serial9 additional evidence

Behavior portable serial9 (job131486227095) completed/failure; full log and exact assertion/end markers are hosted-serial9-log.txt and hosted-serial9-failure-extract.txt.
All results still bind to875beae3; no source action was taken, and pipeline waits for the complete set.

## Serial3 additional evidence

Behavior portable serial3 (job131486226640) completed/failure; exact log and failure markers are hosted-serial3-log.txt and hosted-serial3-failure-extract.txt.
No independent source repair or rerun occurred; same pipeline still waits for all pending checks.

## Serial5 and serial7 failures

The same-head serial5and7jobs also failed; their full logs and exact extracts are hosted-serial5-log.txt / hosted-serial5-failure-extract.txt and hosted-serial7-log.txt / hosted-serial7-failure-extract.txt.
Serial1completed success; four original CIjobs remain running at this snapshot.
No repair, rerun or waiver has been performed by this worker.

## Serial6 evidence

Serial6(job131486227086) failed; full log and exact markers are hosted-serial6-log.txt / hosted-serial6-failure-extract.txt.
Parallel2and serial8passed, leaving only serial4running in the original workflow snapshot.
Pipeline custody and no-manual-fix boundaries remain unchanged.

## Complete original hosted result

All19same-head check records were inspected with filter=all; counts{'success': 12, 'failure': 7}.
The two workflows are pull_request events; no push-event or duplicate-name checks were omitted from this snapshot.
Serial4and the timing aggregate passed, while seven behavior jobs remain red.
Complete check matrix and URLs are hosted-ci-outcomes.md and hosted-checks-completed.json; events/attempts are hosted-runs-completed.json.
No CI-readiness or merge claim is made; await same-run CI gate/repair.

## Pipeline repair underway

No-mistakes classified the seven failed checks as auto-fix and started CIauto-fix1/3 in the same run after all checks completed.
Actual run-owned child argv1150899/1150910 show nativeCodexgpt-6.1-sol with medium effort.
No manual fix or separate model/reviewer was launched; private task-local observation was renewed before the repair child was captured.
Cause/resolution remain pending pipeline findings and revalidation.

## Final park instruction and attribution

The same-run CIauto-fix turn inspected all seven complete job logs and returned seven ask-user findings without any change, commit or push.
It assessed missing tsc/Pi dependency and existing delivery/timing assertions in unchanged base code as not caused by the PR.
Unchanged failing-test blobs and unchanged runtime/workflow/extension paths are verified in final-attribution-evidence.json; no separate hosted base reproduction was run.
Firstmate instruction007explicitly parks the current run, holds separate baseline recovery scope and forbids accepting redCIor broadening this docs checkpoint.
Final head875beae328ffeece843fa75a4d82f10b98c5eb88/treec50d283b8035936bfb9a10b427fc3e8781f818e4is clean and pushed, privacyPASS0.
Final all19same-head checks:12success/7failure; no green-readiness or merge claim.
Status: unresolved baselineCIrecovery held for separate scope, alongside pending unapproved publica9integration; all original work/backups preserved.
