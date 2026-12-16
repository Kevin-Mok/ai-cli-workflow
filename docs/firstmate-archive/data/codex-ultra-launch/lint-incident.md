# Local lint dependency unavailable

The canonical lint invocation could not start because the current PATH has no ShellCheck.

- Symptom: `bash bin/fm-lint.sh --telemetry .../lint.tsv` exited 1 before analysis.
- Evidence: `lint.log` says ShellCheck 0.11.0 is not found.
- Impact: required shell lint is pending; implementation and focused dispatch validation continue independently.
- Status: resolved using pre-existing tools; canonical lint exited 0 in 22 seconds with three changed shell roots and three valid workflow files.
- Root cause: the pinned binaries existed in a prior task tool directory but were not on this worker PATH.
- Resolution: invocation-local PATH prefix `/home/kevin/coding/firstmate/data/unattended-e2e-trial/tools`; ShellCheck 0.11.0 and actionlint 1.7.12.
- Verification: `lint.tsv` records `root_count=3`, `result_exit=0`; `lint.log` confirms pinned versions and valid workflows.
- Follow-up: no environment change or package installation is necessary for this patch.
- Learning: no new product learning; the failure was an invocation-local PATH gap. `ShellCheck not found` lookup returned unrelated incidents. The read-only learning check returns `new` because this private report has no reviewed ledger entry; tracked ledger registration is outside the worker write scope.
- Scope: the launch brief permits external writes only under this task directory and its exact status/inbox records, so the tracked linux-config learning ledger cannot be modified by this worker.

## Focused adapter regression lint follow-up

Adding the authorized canonical-session regression triggered ShellCheck SC1007 for the empty `TMUX= function` test assignment.
The runtime adapter smoke passed; only the test spelling needs `TMUX=''` to express the same empty environment value without the warning.
No production launch file will change.

The test assignment was corrected to `TMUX=''`; the real tmux smoke passed again and final canonical lint completed with exit 0 for all five changed shell roots and three workflows.
