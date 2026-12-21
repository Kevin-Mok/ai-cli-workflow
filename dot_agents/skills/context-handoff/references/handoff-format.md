# Handoff Artifact Format

Use this format when creating or returning a handoff. Shared evidence, recovery,
retry and authorization controls remain in the entrypoint.

Keep the handoff at most 600 words, using the eight headings below in order.
Deliverables, verdict counts and the resume prompt go outside the eight headings.
The Launch block is required, sits above the eight headings, and does not count
toward the 600 words. Name the agent/harness and the literal command that
reopens this session (read the session id from the harness environment or
session list; never guess).

```markdown
# Handoff: <title>

## Launch this session
- Agent/harness: <harness and shell, e.g. OpenCode CLI in fish>
- Session id: <id, e.g. OPENCODE_SESSION_ID>
- Working directory: <absolute path>
- Resume: `<literal command that reopens this session>`

## Goal and Done Criteria
Goal: <one sentence>
- DC1: <observable acceptance criterion>

## Constraints
- <literal protected state, command, scope, or safety constraint>

## Decisions
- <settled decision and concise rationale>

## Current State
- <confirmed branch, work item, owner, and implementation/test state>

## Evidence and Failed Attempts
- DC1 — <met|open|failed|unknown> — <check> → <observed result> — <evidence link or recovery action>
- Failure: <stable signature> — Attempts: <count> — Last evidence: <link> — Changed since: <fact> — Retry when: <condition>

## Artifacts
- [artifact](path): <why the next agent needs it>

## Blockers
- None — <check that confirmed absence>
- or Unknown — <authoritative source or action needed>
- or <blocker and evidence>

## Ordered Next Actions
1. Owner: <agent or role> — Action: <exact command or edit> — Expected: <observable result> — Stop if: <condition>
```

Return to [the skill entrypoint](../SKILL.md) for shared workflow and safeguards.
