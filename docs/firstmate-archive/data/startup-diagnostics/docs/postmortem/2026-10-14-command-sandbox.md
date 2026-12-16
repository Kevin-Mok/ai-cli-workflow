# Command sandbox unavailable during startup review

This report records a command-runner failure and the verified workaround used to read required startup guidance.
No dependency installation or project change was attempted.

## Symptom and impact

The first read-only command exited 1 before its shell body ran, reporting `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`.
This blocked reading startup instructions through ordinary sandboxed execution.

## Evidence and lookup

The identical scoped skill read succeeded with exit 0 through approved `require_escalated` execution.
A subsequent approved `git status --short` succeeded with no output before this private record was written.
The lookup query was `bwrap loopback Failed RTM_NEWADDR`.
The canonical postmortem-memory helper returned `ext-sandbox-loopback` and `local-sandbox-loopback-approved-route`, both recorded as verified workarounds.
Their execution-environments reference sections match the observed pre-execution failure and approved-route success.

## Status, cause, and resolution

Status: verified workaround; the ordinary sandbox remains unresolved.
The failure occurred during Bubblewrap loopback initialization, before repository commands ran.
The underlying host restriction was not investigated or changed.
Approved execution outside the failed sandbox worked for scoped reads and repository status.

## Follow-up and learning

No new reusable learning beyond the existing sandbox-workaround findings was identified.
Canonical registration of this report's hash and alias remains outstanding in `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/sources.json`.
That separate project's tracked material was not modified: this operator session has neither concrete approval for that project operation nor the required tools to delegate it.
Installed skill copies were not edited.
Dependency installation requires explicit current-session consent under the bootstrap-diagnostics skill.
No worker is active and no new supervision cycle is needed.
