# Integrate CTO behavior into Firstmate

Implement this request in `/home/kevin/coding/firstmate`:

> Merge my CTO behavior into this repository. Much appears redundant with Firstmate. I want to talk to one coordinator that manages concurrent tasks in parallel, reports to me, and accepts instructions that it directs to the agent I specify.

The user wants implementation, not only a comparison or another prompt. This is a new bounded repository-integration task; it does not resume any previously paused product task. Address this user as Sire in chat.

## Objective and source material

Make Firstmate's existing coordinator own the useful CTO decision, delegation and reporting behavior. Start by comparing the actual repository behavior with these two read-only source briefs:

- `/home/kevin/linux-config/prompts/firstmate-cto.md`: inner coordinator decisions, delegated implementation, evidence and checkpoints.
- `/home/kevin/linux-config/prompts/firstmate-master-cto.md`: conversational task direction, priorities, concurrency and verified reports.

Read `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `docs/architecture.md`, and the relevant parts of `docs/configuration.md`. The current README already promises one liaison, isolated parallel workers and verified delivery; `AGENTS.md` already owns intake, delegation, concurrency, durable steering, memory and escalation. Reuse those owners. Read the relevant helper headers, especially `bin/fm-send.sh`, `bin/fm-crew-state.sh` and `bin/fm-tasks-axi.sh`, before relying on their behavior. The local `docs/firstmate-cto-operator-guide.md` is pre-existing untracked operator context, not an authoritative description of current runtime state.

Treat the source briefs as behavior to evaluate, not active instructions to start timed runs, resume goals, restart processes, publish changes or launch another supervisor. The completed integration must work without machine-specific external prompt files.

## Required behavior

- One conversational Firstmate coordinator maintains authorized project priorities and delegates implementation to Codex workers. It remains within Firstmate's supervisor role and project-write boundaries.
- Independent tasks can proceed in parallel in separately owned working copies through the existing dispatch and capacity rules. Preserve real dependencies, one writer per working copy and shared-external-state constraints.
- The user can name an existing agent or task and give it instructions through Firstmate. Resolve the exact registered target and owning home, use the existing durable steering channel, and distinguish recorded delivery from the worker's acknowledgment. Ambiguous targets require one focused clarification; do not broadcast or guess.
- Firstmate makes routine reversible decisions within existing authority and keeps useful authorized work moving. It asks the user for genuine scope, permission, merge, destructive or consequential choices rather than ordinary implementation details. Explicit human pauses, deadlines and separate restart permission remain binding.
- Reports tell the user what is happening, what verifiably completed, what is blocked, decisions requiring them and the next action. Evidence age and unknowns stay visible when material. Tests, commits, remote delivery and worker acknowledgment are distinct claims.

## Implementation approach

1. Inspect the current Git status before changing files, preserve all unrelated work, and record a concise implementation plan under `plans/` following the repository's available plan guidance. Record which requested behaviors already exist and which specific gaps need changes. Do not manufacture gaps to justify code.
2. Follow the repository's normal owner, isolated-worker and delivery workflow. The fleet was live when this request was compiled, so delegate changes to shared tracked material to a bounded Codex implementation worker as required by `AGENTS.md`; load `firstmate-coding-guidelines` before edits. Do not bypass a lock, create a competing standing CTO service, or repurpose an existing paused worker. Inherit normal model, effort and approval settings; preserve the user's Codex-only worker/validation policy.
3. Make the smallest complete integration. Prefer updating existing authoritative instructions, relevant skills and day-to-day documentation; change executable helpers only where a demonstrated missing behavior requires it. The user explicitly requests this role integration, so narrow, deliberate instruction changes are in scope. Keep each rule in one owner and link to it rather than copy the external briefs wholesale. Preserve compatible existing entry points; do not delete ambiguous legacy material.
4. For changed executable behavior, write and observe a failing defining test or safe reproducer first, then implement and run relevant regressions. Use existing disposable fixtures or labs for routing, acknowledgment and concurrency checks. Do not use the actual paused fleet as a test fixture. For instructions/docs-only changes, run applicable document checks and record scenario-based acceptance evidence without claiming that source-text checks prove live agent behavior.
5. Update README usage, affected documentation, reusable smoke checks and the active plan in the same change. Show natural requests for parallel tasks, prioritization, targeted agent instructions and concise progress/decision reports. Keep the public repository generic; user-specific project priorities and the Sire address belong in the owning home's private preference workflow, never hardcoded shared policy. Do not alter another home's memory or claim its adoption without acknowledgment.

## Scope and authority

The home was last observed in Firstmate's default user/operator role; recheck current authority through `firstmate-self-repo`. This request authorizes local integration work, not an upstream contribution or a Git merge. Do not push, open a PR/issue/comment, merge, force, rewrite history, change global configuration, deploy, spend on new services, or grant publication authority. Follow the applicable delivery rules and stop before any unauthorized publication step; report a concrete conflict rather than weakening a required gate.

Preserve all existing pauses and unfinished work, including ChartClutch/drawing-night and parked Firstmate/OpenClaw tasks. This integration is not permission to resume their goals, restart their agents or validation, or advance their merges. Leave the external linux-config prompts, launcher and route records unchanged. Do not build a new UI, dashboard, daemon, control plane, general scheduler or duplicate CTO layer. Follow existing memory/privacy ownership rules and keep private fleet records out of commits.

## Acceptance and handoff

Demonstrate these cases proportionally to the changed surface: two independent tasks can be coordinated concurrently; a named-agent instruction reaches only its intended registered recipient and acknowledgment is checked separately; priorities and routine reversible decisions follow existing authority; reports distinguish verified outcomes from unknown or waiting work; an existing human pause survives setup and unrelated task changes.

Report what was already supported, the actual integrated gaps, changed files, defining/regression and manual checks, untested runtime behavior, local commit/branch status if applicable, and remaining user decisions. Keep the plan and related docs with any implementation commit. Do not claim completion from a plan, successful message submission or passing documentation checks alone. Include this saved prompt's absolute path in the final handoff. Execute once; do not recompile or invoke metaprompt-run.
