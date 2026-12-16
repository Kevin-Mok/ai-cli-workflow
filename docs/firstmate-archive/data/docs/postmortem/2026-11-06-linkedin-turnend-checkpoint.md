# Foreground checkpoint singleton loss during LinkedIn review

This records supervision repair after a turn-end guard, preserving the retained task and project work.

- Trigger: turn-end guard requested bin/fm-watch-checkpoint.sh --seconds 180 for one in-flight task.
- Symptom: exec session 58315 exited 1 with watcher singleton lock removed diagnostic naming /home/kevin/coding/firstmate/state.
- Impact: no continuous supervision claim is possible; no project file, worker lifecycle or delivery status changed.
- Evidence: wake drain had no task events; sandbox crew-state returned backend unreadable, which does not establish a dead worker.
- Prior lookup: canonical postmortem-memory search watcher singleton lock removed checkpoint supervision returned unrelated findings; none adopted.
- Existing evidence: docs/postmortem/2026-11-06-foreground-checkpoint-lock-removed.md and docs/postmortem/2026-11-06-supervision-checkpoint-lock-removed.md document the same symptom and a host-process-visibility workaround.
- Cause: unresolved. Sandbox PID namespace mismatch is a documented hypothesis, not proof of the actor removing the lock. The diagnostic does not establish deletion of the whole state directory.
- Current status: host-visible wake reconciliation started before a supported checkpoint retry. No lock files were manually removed.
- Next: acknowledge the exact host-visible recovery generation and run the supported bounded checkpoint in the same host process namespace.
- Learning: no new reusable finding beyond the existing incident limitation. Canonical ledger registration under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ is outside writable roots; installed copies remain untouched.

## Verified continuation

Host-visible drain completed with no task events; recovery generation 2521202.1794002081.Ort78G was acknowledged. The next supported checkpoint refused a second watcher because PID 2536147 was already live. Host ps verified its command is this home bin/fm-watch.sh, beneath timeout and checkpoint PID 2536112, beneath native Codex PID 610806 from session-start lock ownership. Heartbeat age was 2.2 seconds. A fresh host-visible wake drain exited 0 without a watcher-down warning. The existing same-session bounded checkpoint was preserved.

Operational recovery was observed; continuous future operation and the original singleton-removing actor remain unverified. No task was merged, steered, stopped or torn down. The canonical learning registration remains outstanding outside writable roots; no new underlying-cause claim is made.
