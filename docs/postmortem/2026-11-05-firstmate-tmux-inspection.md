# Firstmate tmux inspection unavailable

Initial live session inspection was unavailable during preparation of a CTO
coordinator brief. Later, scoped approved host reads established the live panes;
the default sandbox path was not repaired.

## Symptom and impact

On 2026-11-05, a read-only mapping agent ran `tmux list-sessions` and received
`error connecting to /tmp/tmux-1000/default (Operation not permitted)`.
The live owner and health of the illustrated run could not be established.
This does not show that tmux, Firstmate, or a worker failed.

## Evidence and applicability

The active environment restricts filesystem and socket access. The error is
consistent with that boundary; exact host-side cause remains unverified.
Postmortem-memory lookup: `tmux socket Operation not permitted sandbox`.
`ext-sandbox-loopback` and `local-sandbox-loopback-approved-route` describe
related permission boundaries, but neither proves this tmux socket's cause.
No sandbox settings or host permissions were changed. After the user expanded
the task to inspect and control the live run through a master session, the normal
reviewed escalation route allowed the same scoped read-only tmux inspection.

During the operator-guide follow-up, a default-sandbox mapping query again hit
this known socket boundary. Scoped approved host reads then exited 0 and verified
the effective Ctrl+Space prefix, navigation/copy bindings and CTO window names.
This is the same documented inspection workaround, with no new runtime diagnosis.

## Status, resolution, and verification

Status: verified workaround for inspection; default sandbox access unresolved.
An approved `tmux list-sessions` exited 0 and showed the named run. Scoped
`list-panes` and `capture-pane` reads also exited 0: the run contains four worker
panes; two scouts had completed, a review was active, and the writer showed an
active goal/compaction. Native thread readback independently showed an active
coordinator. No send, restart, commit or push was performed by these probes.
The canonical crew helper returned `unknown codex-unverified`, which remains
uncertain telemetry, not proof of a dead worker. Inspection is not verification
of feature correctness or automatic recovery.

## Follow-up and learning

A later setup check ran Bash `type -a refresh-config` even though the helper is
a Fish function. It exited 1 with `refresh-config: not found`; the subsequent
chained directory check did not run. This was a shell-selection mistake, not a
missing installation. The tracked Fish function was readable. Lookup
`fish function command not found bash` matched `local-language-appropriate-validator`;
its shell/type guidance applies. A Fish lookup resolved the function to the
tracked source, but ordinary Fish startup attempted fnm runtime symlinks and
shortcut generation outside the sandbox, producing read-only filesystem errors.
The function lookup itself succeeded. The follow-up directory check used Python
and confirmed the private CTO state had not yet been created. Use no-config Fish
for further inspection, and the normal approved host route for required refresh;
do not install a replacement or alter permissions as a diagnostic shortcut.

A documentation probe piped a full tmux manual through `col`, `rg` and `head`;
the early-closing consumer produced broken-pipe diagnostics despite pipeline
exit 0. Direct bounded extraction avoided the pipeline. No state changed and no
new runtime diagnosis follows from that tooling error.

A plan rewrite attempted delete-plus-add of the same path in one apply_patch
request. The patch validator rejected the duplicate target before changing any
file. Replace the existing document in one write/update instead. This is patch
construction error, not a filesystem permission failure or lost plan content.

A defensive Fleet-pane reload guard required the transient foreground command
to equal `python3`; it refused the observed different value and performed no
reload. A pane's current child command is not a stable ownership identity.
Inspect the exact pane ID and original launch command before a targeted reload;
do not loosen the guard into a broad process kill.
That inspection showed the expected owned Fleet launch command with a Fish
foreground shell. A targeted respawn of only that pane then exited 0; installed
status and idempotent start also passed. The CTO chat and workers remained live.

For actual adoption, preserve native ownership and verify acknowledgment. No new
reusable rule is needed: the observed approved scoped-read workaround is already
covered by environment-boundary guidance. Register this report as an explicit
no-new-learning review. Do not treat this probe as a reason to disable sandboxing,
retry indefinitely, or launch a competing Firstmate primary.
