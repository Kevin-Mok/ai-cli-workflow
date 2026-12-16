# Firstmate local CI terminated during lint

The required affected Linux check for `ff25ec48` against `5a879390` stopped during canonical lint. The merge and push still require a successful run on this exact candidate and base.

- Symptom and evidence. Command session `75557` exited 143 after its last heartbeat at 1,005 seconds. Its workflow log under `runs/ff25ec48844e63189bb18f15e9581d4fa9705c8e.nVmVDn3K` ends during full ShellCheck followed by the Herdr cleanup. No assertion failure was logged and no pass was recorded. The terminating signal's sender is unknown.
- Prior incident lookup. Searched `runner SIGTERM exit 143 process durable detached systemd`. `local-command-completion-launch-namespace` applies to checking the original tool session result. The retained session explicitly exited 143, so the result cannot be recovered by waiting on it.
- Recovery. Retry the same candidate, base, and v8 runner as a transient user service so its lifetime does not depend on a command session. Read the service journal and the workflow log. Full validation is pending.

The retry is active as `firstmate-local-ci-ff25ec48.service`. The journal identifies the exact candidate and base, and `runs/ff25ec48844e63189bb18f15e9581d4fa9705c8e.2PCYZpbs` contains its logs. Startup verifies execution in the new service. It does not establish why the first run ended or prove that this retry will complete. No new general finding is warranted until the retry produces completion evidence.
