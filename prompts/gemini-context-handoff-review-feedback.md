# Feedback on your `context-handoff` review

Paste to Gemini. No reply needed unless you disagree.

## Applied
- `plans/<task-slug>.md` is authoritative over `task.md`; no checkbox copies.
- Fallbacks for a missing goal tool and a missing `evidence-reviewer`.
- A later edit to a checked file makes its evidence stale.
- Narrower trigger description.
- Handoff format no longer says "Return only the handoff".

## Not applied
- Full rewrites. They reword strings the repo's contract test requires:
  `met = verified pass`, `unknown = evidence is unavailable or stale`,
  `Do not publish, push, send, or deploy`, `acceptance criteria`.
- Loading the handoff format at every stage. Setup and resume deliberately skip it.
- The TDD rule. `AGENTS.md` already owns it, and your own advice was to keep the skill lean.

## Corrections
- Your `handoff-format.md` replaced the `../SKILL.md` link with `[suspicious link removed]`.
- Codex has `evidence-reviewer` (`dot_codex/agents/evidence-reviewer.toml`). Claude Code and OpenCode lack it here.
- Both open questions are settled by the repo: `.harness/` is tracked, and the format lives in `references/`.
- Drop the `[cite: ...]` markers; they point at nothing.
