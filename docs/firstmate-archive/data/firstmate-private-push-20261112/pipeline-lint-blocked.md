# Historical snapshot

This file records the earlier missing-linter gate, now resolved by pinned dependency provisioning and same-run lint success.
It is not current run state.
Use [report.md](report.md), [progress.md](progress.md) and [final-report.md](final-report.md) for the current pushed head, CI hold, source verification and residuals.

---

# Private pipeline lint blocker

Run 01M78R2K4XX6Q044J4AW2EZH38 is parked at lint finding lint-1 because ShellCheck 0.11.0 is unavailable.
Daemon health is verified; this is a dependency block, not a dead run.
No lint approval, skip, waiver, abort/restart, tool upgrade or global edit was performed.

## Preserved work

Submitted caller head remains 3bf45db800c892359639ddcb30080026517c1ae6, clean and pipeline-owned.
Current unpublished pipeline head is 875beae328ffeece843fa75a4d82f10b98c5eb88.
Pipeline Document added no-mistakes(document): docs: align private repository and archive guidance.
It routed README remote-policy wording to AGENTS.repo.md, removed the stale address in the sample reply, added the drawing request's historical-archive warning and removed its trailing blank line.
These were documentation misses in the submitted checkpoint, now corrected by the pipeline.
Review completed with no findings; the Test no-surface result was approved only with firstmate's exact supplied reason, persisted in approval_reason (not override_reason).
Live model compliance, daily maintenance and public upstream integration remain unverified and disclosed.
Document completed; actual native Codex Review/Test/Document argv verify gpt-6.1-sol and medium for each model invocation, including native binary descendants.
Intent omission remains bound to the run; no manual edits were made under custody.

## Exact lint evidence

Finding id lint-1, severity warning, action empty, description: linter found issues (exit code 1).
Summary: fm-lint.sh: ShellCheck not found; install ShellCheck 0.11.0 with bin/fm-install-shellcheck.sh <destination-directory> and put that directory on PATH.
Caller command lookup also found no actionlint executable on PATH; required version availability is not yet established.
Full current state: nm-lint-gate-status.txt; structured Test/lint records: nm-test-lint-gate-evidence.json.
Private incident: docs/postmortem/2026-11-12-pipeline-lint-dependency.md in this task directory.

## Continuation

Firstmate must resolve or authorize the pinned dependency availability; do not skip/approve the failed lint step.
After supported provisioning, respond through no-mistakes axi respond --step lint --action fix --findings lint-1 with firstmate's exact authorized instructions, letting the pipeline rerun and own any fix.
Restart only task-local observer before the next drive call; old observer stopped while parked.
No push/private PR/hosted CI has occurred; do not report readiness.
The original public a9 rebase remains pending/unapproved; no import or approval binding changed.
Pipeline custody and every existing backup remain preserved.
