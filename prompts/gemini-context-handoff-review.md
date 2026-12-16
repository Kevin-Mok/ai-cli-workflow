# Review and revise the `context-handoff` skill

Paste this to Gemini with the two attached files: `SKILL.md` and `handoff-format.md`. This is a review, not an implementation task. Do not invent files, commands, or repo state; quote the attached text when pointing at a problem.

## Context

`context-handoff` is a locally adapted skill used by coding agents in `/home/kevin/linux-config` for long tasks, saved briefs, evidence review, and resuming after interruption or context compression. It replaced an earlier `long-task-harness` skill. The skill is intentionally terse and tool-agnostic, but it must work across OpenCode, Claude Code, and Codex.

Repo rules that interact with this skill:

- Non-trivial work uses an ExecPlan under `plans/<task-slug>.md`; plans must be decision-complete with scope, assumptions, checkboxes, risks, verification evidence, and review notes.
- Work spanning sessions uses `context-handoff` (brief, `/goal`, `evidence-reviewer` pass, `progress.md` handoff). Matching plan updates are committed with the work.
- Tests come before behavior changes: write the defining test, observe RED, implement the minimum GREEN change.
- Evidence precedes every completion claim: run the proving command fresh, read full output, report the actual result.
- Handoffs use the repo-first Markdown destination, not temporary directories.
- Subagents are spawned for independent parallel tasks or root-cause analysis; parallel code-writing subagents each get their own worktree except where `xqc-swarm` applies.

## What I need from you

1. **Contradictions and ambiguity.** Find places where the skill conflicts with the repo rules above or with itself. Example areas to check: when `task.md` vs `plans/<task-slug>.md` is authoritative; the goal step when no goal facility exists; whether stage updates duplicate plan checkboxes; how `evidence-reviewer` works if that agent is unavailable or non-independent.
2. **Missing operational detail.** Identify steps that a fresh agent cannot execute as written. Separate truly required detail from detail that should stay out to keep the skill lean.
3. **Failure modes.** Name concrete ways this procedure wastes tokens, stalls, over-processes small tasks, or produces handoffs that look complete while evidence is stale or unverified.
4. **Concrete revisions.** Return a revised `SKILL.md` and `handoff-format.md` as complete Markdown blocks, preserving the frontmatter, the adapted marker, and the eight-heading handoff format unless you give a strong reason to change it. Keep the result no longer than the originals unless added text removes a demonstrated failure. Mark every changed line's intent in a short change log after the blocks.
5. **Open questions.** List only decisions that need Kevin's input; do not pad with questions already answered by the attached files or context.

Output in this order: findings, revised `SKILL.md`, revised `handoff-format.md`, change log, open questions.
