# Native Night executor effort mismatch

This report records why the authorized LinkedIn Night executor stopped before project work. Correct the same native task to MEDIUM, verify a new turn receipt, and then continue the saved contract under normal permissions.

## Symptom and impact

Required gpt-6.1-sol/medium, observed gpt-6.1-sol/xhigh in the native turn_context. Source research, implementation and live acceptance did not begin. Existing paused workers/cooldown were preserved.

## Evidence

- ../.. relative private runtime-gate.json contains the exact selected fields from native rollout 01a1d171-b0c2-70e1-8fc6-766094ae24bd.
- Normal on-request workspace-write/network-disabled permissions were observed. No project worktree was created, so project-scoped write/run permissions remain unverified.
- Available native task tools expose create/read/send/title/worktree operations, no documented current-task effort setter. No undocumented parameter was attempted.
- Canonical memory helper invocation with --compact unexpectedly exited 2 (unsupported option); the canonical skill's invocation without that option exited 0. No project command failed.

## Lookup and applicability

Query: Codex fresh thread inherited xhigh medium effort runtime mismatch. Canonical helper completed without --compact. Broad matches concerned exact launcher runtime verification, benchmark state and completion receipts, with no established remedy for this native task's effort mismatch. No prior fix applied. Local native turn_context is the direct reproducer/evidence.

## Status, cause and next steps

Unresolved runtime selection mismatch; origin of xhigh selection is unproved. Do not infer model compliance from prompt text or global defaults. No implementation or workaround is claimed. Set MEDIUM on the same native task and verify its fresh receipt. No pipeline or worker restart is authorized by this report.

## Learning ownership

Canonical registration under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ is outside current writable roots and outside this project task scope. No installed-copy or canonical writes attempted. Owner action remains M5 in NIGHT_NOTE.md. A targeted check is expected to report this new report unreviewed until registration.
