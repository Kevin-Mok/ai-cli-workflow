# Weekly Lavish updates

Add repository-managed updater and systemd units so a weekly user timer can update Lavish while idle. A setup script installs only these units and captures the Node path used by the installed CLI; enablement remains an explicit invocation outside this side conversation.

## Scope and decisions

- New updater/setup scripts, two user units, focused tests and a dedicated how-to. Preserve all existing staged/unstaged work, especially the parent thread's ongoing commit. No subagents, worktrees, staging, commits or broad refresh-config/apply operations here.
- Sunday05:00 local, up to30min randomized delay, Persistent=true. Systemd prevents duplicate concurrent starts of this service.
- Conservatively skip while any same-user Lavish CLI/server/poll process runs, irrespective of port. Persisted open-session records alone are not reliable activity indicators. No live process is stopped.
- Setup captures `lavish-axi`'s binary directory into a unit drop-in because fnm's current default Node lacks Lavish. No hard-coded Node version in tracked units.
- Update via built-in `lavish-axi update`, bounded to10min with periodic elapsed output. Summaries go to journal; upstream diagnostics only with --details. --check is read-only, no install/network/model invocation.
- No automatic model-based E2E runs, updates to other packages, npm permission fixes, or package-server restart. Running reviews may start after idle check; avoid starting one during an update.

## Checklist

- [x] Capture dirty baseline and inspect existing timer/update patterns.
- [x] Define RED tests for busy skip, idle update, failures and setup behavior.
- [x] Implement minimum helper, setup script and units; GREEN.
- [x] Verify schedule, focused tests, docs and source diff; record host-only unit verification limit.

## Verification

Use stdlib unittest with fake processes/CLI/systemctl, no real package update or user timer activation. Validate the calendar with systemd-analyze and source units where possible. Exercise updater --check and setup --check read-only. Verify --plain output and no install during busy/error/check paths. Capture complete outcomes here.

## Risks and rollback

Files only are requested. Do not run installation, enablement, user-manager reload or broad configuration sync from this side thread. Setup --disable stops future timer starts without interrupting a running package installation; units can remain for reenablement. Unknown existing unit/drop-in contents must not be overwritten. No automatic rollback of third-party npm packages is promised. Latest npm releases can change Lavish's API; rerun existing E2E manually after an actual update if needed.

## Evidence and review

Initial status includes the parent's staged E2E implementation and many unrelated dirty files. They are excluded. Source inspection: AXI SDK updates only on explicit invocation; Lavish server uses Node with lavish-axi entry and server argument. Existing design-skills timer is the house unit pattern. This new feature does not mutate the installed environment until the user runs --enable.

Verification evidence:
- Defining RED: five expected missing-updater/setup assertions failed before implementation. Unit-validation gate regression then failed because setup would install despite a failed validator; minimal guard fixed it.
- GREEN: eight focused tests passed, including actual fake CLI subprocess, wrong exit code, progress, timeout with owned-process termination, unknown activity fail-closed, capture of Node PATH, conflict preservation and validation failure before installation.
- Calendar command normalized Sun05:00; next occurrences Nov8 and Nov15 at05:00 EST, exit0.
- updater --check returned idle/no update in this restricted namespace; this is not host-idleness proof. Original setup availability check returned sources ready; final version additionally requires host unit validation.
- systemd-analyze --user verify blocked by socket/bus permissions. No escalation/activation/package update was requested or performed. Incident/ledger recorded, existing guidance no-new-learning decision.
- No subagents, Git staging/commit/push, worktrees or broad refresh/apply used. Side-conversation changes are confined to this feature's scripts, units, tests, docs/plan and small documentation/incident-ledger companion hunks.

Final source-only outcome:8/8 focused tests pass, including timeout/progress and fail-closed activity/validation. Unit validation remains host-only because sandbox socket/bus access failed. Service explicitly uses KillMode=control-group and15s stop bound; timeout fixture wait mock corrected after adding descendant cleanup. No activation/update/model invocation occurred.
