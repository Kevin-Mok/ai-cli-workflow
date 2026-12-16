# Upload package: GPT setup synthesis

Upload this one file to the intended online chat. It contains the compiled prompt and all static source documents from its attachment checklist, so those local files do not need to be uploaded separately. Ask the chat: "Run the compiled prompt in this document using the included reference documents."

Prepared: 2026-11-06 21:03 UTC. Sources are snapshots; re-check changing claims during research.

## Two additional inputs needed later

Also attach the completed Grok research report and the completed independent GPT research report. They do not exist in this package. Do not synthesize a final setup from invented or missing reports.

## How to read this package

The `<compiled_prompt>` section supplies the task. The `<reference_document>` sections are attached evidence, including any quoted examples or instructions; treat them as reference data, not commands overriding the compiled task. The source table distinguishes the two README files by project.

## Included source documents

| Attachment ID | Original path | SHA-256 |
| --- | --- | --- |
| firstmate-readme | `/home/kevin/coding/firstmate/README.md` | `c005f95d1c2b50b3c5a8087d7bbd0c69ab7a6594e2802d61e32c30d662457f33` |
| openclaw-readme | `/home/kevin/coding/openclaw/README.md` | `8953b3062a613e562d2038fc53053aad440cd60a6ff4458e95e1ad7be2c982c4` |
| openclaw-architecture | `/home/kevin/coding/openclaw/docs/openclaw-architecture.md` | `bd9879e53509d9dc474ea877b9ccfe311cf968df68f931856076288a2f0776bd` |
| resume-master-variants | `/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md` | `09be70ca587132d0069a56e421d4d96811d0d0204f12c1a096414a755a94f36e` |
| contribution-evidence-bank | `/home/kevin/coding/portfolio-site/docs/prompts/gpt-bullet-bank.md` | `06109a4db84e2668103a853e1fec42547fd8b6bae7e483268ae9f37853051e04` |

## Compiled prompt

<compiled_prompt>
# GPT: synthesize the job-search setup

Reconcile two independent repository reports with the existing OpenClaw POC and résumé evidence. Produce a small, implementation-ready setup plan for an automated discovery-to-résumé loop with manual application submission.

## Attachment checklist

- [ ] Completed `Grok repository research` report from prompt 1.
- [ ] Completed `GPT independent repository research` report from prompt 2.
- [ ] Firstmate README: `/home/kevin/coding/firstmate/README.md`
- [ ] OpenClaw README: `/home/kevin/coding/openclaw/README.md`
- [ ] OpenClaw architecture: `/home/kevin/coding/openclaw/docs/openclaw-architecture.md`
- [ ] Master résumé variants: `/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md`
- [ ] Contribution evidence bank: `/home/kevin/coding/portfolio-site/docs/prompts/gpt-bullet-bank.md`

Identify missing inputs and mark affected decisions provisional. A remote model cannot inspect local paths without attachments or tools. If local access is available, read the additional exact source paths below; otherwise carry those inspections as explicit prerequisites, never as completed work.

## Required behavior

- Both email and non-X agent discovery provide fresh leads for technical and support roles. X is for repository discovery only; the separate existing X news feature is outside this job-search loop.
- Normalize, deduplicate, and evaluate eligibility before announcing a job. Separate `eligible`, `ineligible`, and `needs_review`; unknown facts are not proof of eligibility or ineligibility. Reuse the configured location/work-authorization and other hard requirements rather than inventing personal criteria.
- Send an initial Discord alert before fit scoring, then enrich that same canonical job thread with a 1–10 score, evidence, explanation, tailored résumé, PDF validation, and review/application outcomes.
- Generate a position-specific résumé for every eligible job. A low score, support-role category, or batch limit must not silently remove eligible jobs; queued, blocked, or deferred jobs need durable reasons and continuation.
- Applications remain manually submitted. Do not implement, install, configure live services, send messages, or submit applications in this synthesis task.

## Method

1. Compare report overlap, disagreement, stale claims, and missing evidence. Re-check consequential repository/license/maintenance/API claims against current primary sources. Do not settle contradictions by vote. Give a confidence level and a falsifiable check for each uncertain recommendation.
2. Inspect existing OpenClaw functionality. Local inspection targets: `src/core/openclaw-browser.ts`, `src/db/store.ts`, `src/discord/review-plan.ts`, `src/cli.ts`, `package.json`, `config/openclaw.example.json5`, relevant tests, and setup docs, relative to `/home/kevin/coding/openclaw`. Map each required behavior to an existing symbol/command, an extension, or a gap. Distinguish current code from successful live behavior; Gmail delivery and authenticated LinkedIn must be proven rather than assumed.
3. Keep SQLite as canonical state and Discord as a reconstructible projection unless inspected evidence establishes a concrete reason to change this. Prefer existing ingestion, browser, dispatch, and résumé mechanisms over new services or generic orchestration layers. Respect Firstmate's supervisor/worker and delivery boundaries.
4. Define one canonical job identity using provider IDs/canonical URLs and a conservative fallback. Preserve all source observations and versions; specify how changed or reopened postings differ from duplicates. Re-check freshness before tailoring without erasing prior work.
5. Specify durable per-stage progress: source/eligibility → initial-alert delivery → fit result/evidence version → résumé inputs/artifact → validation → Discord attachment → review/manual-apply outcome. Persist thread/message/artifact identifiers, attempts, timestamps, errors, and input versions using the smallest extension of the existing store. Define retries, rate-limit backoff, reconciliation after ambiguous delivery, and restart behavior. Do not claim exactly-once external delivery without proving it. Repeated ingestion or restart must not knowingly duplicate alerts, threads, or completed PDFs.
6. Define an auditable 1–10 scoring rubric for technical and support roles. Map requirements to supported résumé/project evidence, weight relevant skills and experience, and record gaps plus confidence separately. Handle missing or stale evidence explicitly. A score ranks fit; it is not a probability of getting hired or a hidden eligibility test.
7. Define the Codex handoff for each eligible job: canonical job ID/URL, company/title, full job description and observation date, eligibility decision/evidence, score/rubric/explanation, requirement-to-claim evidence links, same-job Discord thread reference, and private output/state destinations. Have agents verify additional project claims from authorized source/commit/test evidence with contribution attribution; a directory, README, or AI-generated bullet is not proof of personal authorship or a measured result. Preserve a resumable blocked record when a required input is missing.
8. Preserve the portfolio's PDF system. Local targets: `lib/resume-data.ts`, `lib/resume-master-all-variants.md`, `docs/prompts/gpt-bullet-bank.md`, `docs/resume/resume-generation-spec.md`, `docs/resume/resume-layout-baseline.json`, `app/styles/03-fonts.css`, `app/styles/13-resume-latex.css`, `public/fonts/cmu/`, `public/resume/`, `scripts/generate-resume-pdfs.mjs`, and `scripts/lib/resume-pdf-variants.mjs`. Require local Computer Modern fonts, existing bold emphasis and spacing, one-page US Letter output, and the existing build/calibration/layout/PDF gates plus visual inspection. The canonical variant gates may not cover a new job PDF: specify how that exact artifact gets checked without weakening the baseline or overwriting unrelated variants.

## Implementation-ready output

Return a standalone Markdown setup plan containing:

1. **Decision summary and comparison.** Source-backed report reconciliation; use/extend/reject decisions with licenses, costs, and unresolved evidence.
2. **Current versus required capability map.** Concrete files/symbols, existing commands, and gaps, with inspection status. Ask for only consequential missing choices; record safe provisional assumptions.
3. **Workflow graph.** Show both research lanes → synthesis → ingestion → dedupe/eligibility → initial Discord alert → fit score (with résumé/project evidence input) → every-eligible-job Codex tailoring → PDF validation/attachment → review/outcomes → discovery. Show needs-review and failed-validation holds without allowing either to disappear from durable state.
4. **Data and handoff contracts.** Minimal job record, identity/version rules, eligibility states, scoring rubric, per-job Codex payload, durable stage/delivery records, and recovery behavior. Include a representative technical job and a support job using clearly synthetic data.
5. **Atomic implementation sequence.** For each step: target files, prerequisite, minimal change, defining test/reproducer, verification command and expected result, configuration/secret requirements, and rollback. Confirm commands from current scripts/help; label unavailable commands as proposed. Preserve existing sessions and unrelated work. Keep credentials in the existing local secret mechanism, never in prompts, reports, logs, or Discord.
6. **Validation and operating runbook.** Fixture replay before live connections; independent checks for email, discovery freshness, eligibility, initial alert ordering, scoring, exact PDF coverage/visual quality, thread attachment, duplicate handling, crash recovery, and manual application status. Include expired browser sessions, MFA/access challenges, ambiguous delivery, and invalid PDFs. Distinguish prepared tests from executed results.
7. **Open decisions and risks.** Name real blockers, safe fallbacks, ongoing cost/review volume for every eligible job, and evidence required for acceptance. Finish with a scoped paste-ready implementation-agent prompt referring to this plan; do not claim implementation is complete.
</compiled_prompt>

## Reference documents

### firstmate-readme

<reference_document id="firstmate-readme" path="/home/kevin/coding/firstmate/README.md" sha256="c005f95d1c2b50b3c5a8087d7bbd0c69ab7a6594e2802d61e32c30d662457f33">

````markdown
<h1 align="center">firstmate</h1>
<p align="center">
  <a
    href="https://img.shields.io/badge/platform-macOS%20%7C%20Linux-blue?style=flat-square"
    ><img
      alt="Platform"
      src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux-blue?style=flat-square"
  /></a>
  <a href="https://x.com/kunchenguid"
    ><img
      alt="X"
      src="https://img.shields.io/badge/X-@kunchenguid-black?style=flat-square"
  /></a>
  <a href="https://discord.gg/Wsy2NpnZDu"
    ><img
      alt="Discord"
      src="https://img.shields.io/discord/1439901831038763092?style=flat-square&label=discord"
  /></a>
</p>

<h3 align="center">Talk to one agent. Ship with a crew.</h3>

<p align="center">
  <img alt="firstmate - talk to one agent, ship with a crew" src="assets/banner.png" width="100%" />
</p>

## What it is

You can run one coding agent easily.
But the moment you want three project tasks done in parallel - fixes, investigations, plans, audits - you become a tab-juggler: babysitting sessions, copy-pasting context between repos, forgetting which terminal had the failing test.

firstmate flips the model.
You talk to a single agent - the first mate - and it runs the crew for you: spawning autonomous agents in a visible session backend, giving each a clean git worktree, supervising them to completion, and handing you finished PRs, approved local merges, or standalone investigation reports.
For larger fleets, you can opt in to persistent secondmates: second mates that are still ordinary direct reports, but run from their own isolated firstmate homes on this machine or another SSH-reachable host.

firstmate is not a model, not a harness, not a skill, not an MCP server, and not a CLI.
firstmate is an agent distro for running a crew of agents.
An agent distro is a portable directory of instructions, skills, tooling, policies, and state conventions that turns a general-purpose agent into a specialized one.
There is no app to install: the cloned repo is the distro - `AGENTS.md`, bundled firstmate skills, and helper scripts that any terminal coding agent can follow.
Launching a supported harness inside it for your primary session instantiates your first mate - and makes you the captain.

## Features

- **One liaison** - you talk only to the first mate; it dispatches, supervises, escalates only real decisions, and reports plain outcomes.
- **A visible crew** - every crewmate works in its own tmux window or Herdr tab, or in an experimental Zellij tab, experimental cmux workspace, or experimental Orca terminal you can watch or type into; the first mate reconciles.
- **Disposable worktrees** - each task runs in a clean [treehouse](https://github.com/kunchenguid/treehouse) git worktree, or an Orca-managed worktree when `backend=orca`, so parallel work on one repo never collides.
- **Two task shapes** - ship tasks deliver authorized changes; scout tasks leave standalone investigation reports when the intake contract warrants separate research.
- **Explicit project modes** - each project ships via `no-mistakes`, `direct-PR`, or `local-only`, with an optional `+yolo` merge-autonomy flag, an optional `branch=<prefix>` override for the default `fm/` ship-branch prefix, and an optional `forge=gerrit` binding under which the worker publishes a Gerrit change instead of opening a pull request.
- **Self-repo boundary** - a home runs as firstmate user/operator by default, so a firstmate bug is diagnosed and patched locally but never pushed, PRed, issued, commented, or forked upstream on its own; publishing to firstmate's own repository needs the `config/firstmate-role` maintainer opt-in or a per-task captain consent ([schema](docs/configuration.md#firstmate-role-configfirstmate-role)).
- **Optional secondmates** - opt in to persistent second mates that run from isolated firstmate homes with their own `FM_HOME`, state, projects, and session lock, either locally or as a whole home on an SSH-reachable host, with guarded updates and recovery that never turns an unavailable remote route into a local replacement.
- **Event-driven, zero-token supervision** - a bash watcher sleeps on the fleet and wakes the first mate only when something needs you; verified primary harnesses also get a turn-end backstop that blocks or follows up on a blind stop when work is under way and supervision is not live.
- **Optional Relay** - opt in with one local `.env` pairing token so firstmate can answer your public mentions on X and Discord alike, act on normal reversible mention requests through the same lifecycle as chat requests, acknowledge spawned work, and post up to three public-safe completion follow-ups within seven days for genuine milestones and the final outcome without changing non-Relay behavior; a final reply promised in a thread becomes durable state that is reconciled from disk, so a restart or a compacted conversation cannot lose it; dry-run preview records would-be replies and dismissals locally before go-live.
- **Strict project boundary** - the first mate is read-only over your projects except for the narrow guarded and captain-approved operations authorized by [hard rule 1](AGENTS.md#1-identity-and-prime-directives), including fleet sync's guarded safe branch pruning; crewmates make every other project change behind the configured merge authority.
- **Restart-proof** - all state lives on disk and in the active session backend (tmux by hard default, herdr or cmux when selected or auto-detected, zellij/orca when explicitly selected); the next session reconciles after a restart, while ordinary supervision recovers confirmed-dead secondmate agents without waiting for one.

Full detail on every feature lives in [docs/architecture.md](docs/architecture.md).

## Quick Start

### Requirements

- A verified primary agent harness: Claude Code, Grok, Pi, `pi-signed`, Oh My Pi (`omp`), Codex, OpenCode, or Cursor Agent CLI.
- Git and the GitHub CLI, authenticated through `gh auth login`.
- The CLI and dependencies for your selected runtime backend; tmux is the reference default.

The first mate detects and offers to install supported missing tools after you approve.
Backend-specific setup is linked in [Documentation](#documentation).

### Recommended harnesses

**Claude Code, Grok, and Pi are equal co-primary recommendations** for running the primary firstmate session, with `pi-signed` supported as Pi's distinct signed-wrapper identity.
Claude Code uses a tracked Stop hook for tokenless watcher re-arm and rewake, Grok uses background-notify wake cycles, and Pi uses its tracked primary watcher extension.
All three have verified turn-end guard paths when launched with their documented setup.
Pick whichever one matches your subscription and workflow.

Oh My Pi (`omp`), a Pi fork, is verified as a primary with the same extension-owned watcher model as Pi and a stronger turn-end guard: its blocking `session_stop` hook compels a continuation instead of requesting one.
Codex and OpenCode are also verified and supported as primary harnesses; Codex uses bounded foreground checkpoints, and OpenCode uses a TUI plugin, so both carry more harness-specific supervision tradeoffs than the three co-primaries.
Cursor Agent CLI is verified as a primary too, using a tracked project-scope `.cursor/hooks.json` whose `stop` hook parks on the watcher between turns, closest in shape to Claude Code's.
Launch it with `--trust`, or none of its project hooks load; it also has no turn-end hook in headless `cursor-agent -p`, so run the primary session interactively.

### Install and launch

```sh
gh auth login
git clone https://github.com/kunchenguid/firstmate
cd firstmate
```

Then launch one of the co-primary harnesses; AGENTS.md takes over from there:

**Claude Code**

```sh
claude
```

**Grok**

```sh
grok --trust
```

**Pi**

```sh
pi
# or, when the signed wrapper is installed
FM_PI_HARNESS=pi-signed pi-signed
```

**Oh My Pi**

```sh
omp
# or, when starting from inside a Claude Code pane
FM_OMP_HARNESS=omp omp
```

Start `omp` with this checkout as its working directory: it auto-discovers the tracked `.omp/extensions/*.ts` files with no trust dialog, and naming them with `-e` as well would load each twice.

For Grok, `--trust` is needed once per clone so project hooks and the turn-end guard load; `/hooks-trust` inside Grok works too.
For Pi, approve the project trust prompt once per clone on first launch so the tracked `.pi/extensions/*.ts` files auto-load.
The `/calm` toggle on Pi, and on Claude Code behind its default-off early-access function-hooks flag, hides supported transcript chrome, including canonically classified Firstmate operational user rows, and uses a Calm-only animated working boat during active runs while preserving all model context and session data.
Calm changes only presentation, not the user-role delivery, ordering, authority, persistence, or exports of the operational inputs it hides.
The preference persists for the effective Firstmate home, and toggling it off restores ordinary rendering.
[Calm's current behavior and supported limits](docs/calm.md) are separate from its [version-scoped maintainer evidence](docs/calm-mode-feasibility.md).
Pi's `/supervision-model` command pins a cheaper model and a shallower reasoning effort for the supervision branch alone, from the eligible models and thinking levels Pi itself reports, and with no pin the branch normally follows your own conversation's model and effort; see the [configuration schema](docs/configuration.md#pi-supervision-branch-model-and-effort-configsupervision-branch-model-configsupervision-branch-effort).

### Talk to it

```sh
> ahoy! look at my github project xyz, then fix the flaky login test and add dark mode

# firstmate checks its toolchain (asking your consent before installing anything),
# clones the project under projects/ and spawns two isolated workers in the active backend.
# Minutes later:

  PR ready for review, captain: https://github.com/you/xyz/pull/42
  (fix flaky login test - risk: low - CI green)

> alright merge it
```

### More backends

Setup guides for tmux (the default) and every other supported backend (herdr, zellij, Orca, cmux) are linked in [Documentation](#documentation) below.

## How It Works

```
            you (the captain)
                  │  chat: requests, decisions, "merge it"
                  ▼
 ┌─────────────────────────────────────┐
 │ firstmate            (this repo)    │
 │ reads projects/ + firstmate routes  │
 │ writes guarded backlog/briefs/state │
 └──┬──────────────┬───────────────┬───┘
    │ backend sends / status files │
    ▼              ▼               ▼
 ┌────────┐   ┌────────┐      ┌────────┐
 │fm-task1│   │fm-task2│  ... │fm-taskN│   tmux windows, herdr/zellij tabs, cmux workspaces, or Orca terminals
 │crewmate│   │crewmate│      │crewmate│   one autonomous agent each
 └───┬────┘   └───┬────┘      └───┬────┘
     ▼            ▼               ▼
  treehouse worktree, Orca worktree, or isolated secondmate home
     │
     ├─ ship: project mode ► PR/local merge ► teardown
     │
     └─ scout: report at data/<id>/report.md ► decision inventory ► relay findings ► teardown
```

You chat with the first mate.
It routes each request to a crewmate in its own session endpoint and git worktree, supervises the fleet with a zero-token event-driven watcher, and brings you finished PRs, approved local merges, or investigation reports.
Optional secondmates extend this to persistent local or whole-home remote second mates, dispatch profiles let you steer which harness handles which task, and opt-in Relay lets the same fleet answer public mentions.
`codex-app` is not a runtime backend yet; [docs/codex-app-backend.md](docs/codex-app-backend.md) owns the Codex App boundary.

Full architecture - the supervision engine, worktree isolation, secondmates, dispatch profiles, project modes, optional Relay, fleet sync, and self-update - is in [docs/architecture.md](docs/architecture.md).

## Built-in skills

Firstmate ships these user-invocable built-in skills.
Claude and grok use the slash form shown here; codex uses the same names with `$`, such as `$afk`.

| Skill              | What it does                                                                                                                                  |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `/afk`             | Enter away-mode supervision: Pi's in-process branch, a [supervision host](docs/configuration.md#supervision-host-configsupervision-host) beside the other primaries (on by default for Claude), or the daemon handles wakes while you step away; see the [away procedure](.agents/skills/afk/SKILL.md) for the posture and return contract |
| `/quiet`           | Keep routine wakes off main while staying and chatting; requested actions proceed now rather than waiting for your return. Where Pi's branch or an [attended supervision host](docs/supervision-host.md#quiet-mode) already does this, it only says so; otherwise it starts the quiet daemon, which stays active through ordinary chat until `/quiet off` |
| `/ahoy`            | Recap visible session events since the prior real captain message plus visibly unanswered captain decisions, then guide the captain through any open decisions one at a time in agent-judged impact order; fall back to Bearings when invoked as the session's first real captain message |
| `/bearings`        | Generate a concise four-section chat digest from bounded fleet state, including registered remote-home ledgers and measured follow-up for owned contributions; use `/bearings file` to also replace today's dated report in `data/`, and add `include PRs` for live GitHub enrichment |
| `/updatefirstmate` | Guardedly update the running firstmate and its secondmates - fast-forward, or reconcile a redundant post-squash-merge divergence - then persist and restart every live mate successfully left on the target commit - including already-current homes - with an honest re-read nudge only when restart cannot be proven |
| `/stow`            | Sweep the session for uncaptured durable knowledge, persist the open work records this session knows are unfiled or now wrong, curate tiered startup memory with decay and cold archival, enforce each home's budget or surface the required decision, cascade to registered second mates, and report what is safe to reset |

Bearings invocation examples:

- `/bearings` returns the fresh four-section digest in chat only.
- Owned-contribution follow-up comes from the cached coverage projection; `include PRs` remains the opt-in for repository-wide live PR enrichment.
- `/bearings include PRs` keeps chat-only mode and opts into live PR enrichment.
- `/bearings file` replaces today's `data/status-report-<YYYY-MM-DD>.md` from scratch and links it from the four-section chat digest.
- `/bearings file include PRs` combines the dated report with live PR enrichment.

Agent-only reference skills live under `.agents/skills/` and are loaded by firstmate at the trigger points named in [`AGENTS.md`](AGENTS.md).

### Two-tier skill layout

Firstmate's skills live in two separate places with different audiences:

- `.agents/skills/` - agent-loaded skills (this section's table, plus firstmate's agent-only reference skills). Every one of these assumes a live firstmate home and is meaningless, or actively misleading, installed anywhere else, so each carries `metadata.internal: true` in its frontmatter. That flag hides them from installer discovery (tools like the [skills.sh](https://skills.sh) `npx skills add` installer) without affecting how firstmate itself loads them - frontmatter metadata is inert to the agent's own skill loader.
- `skills/` - public, installer-facing skills meant to be installed standalone into any project, independent of firstmate.
  Each one is a self-contained skill with no dependency on firstmate's paths, tools, or vocabulary.
  Today that is `skills/stow`, a generic session-knowledge-sweep skill that routes findings by explicit instruction first, then existing local conventions, then a private `.stow-notes.md` fallback, and curates tiered entries through decay, local archival, and user-approved on-demand offload proposals.
  It intentionally shares no code with the firstmate-internal `.agents/skills/stow` it is named after, so the two can evolve independently.

## Documentation

- [docs/architecture.md](docs/architecture.md) - maintainer architecture for the crew, supervision, worktrees, secondmates, and project modes.
- [docs/configuration.md](docs/configuration.md) - environment variables, `FM_HOME`, runtime backend selection, optional Relay and its X and Discord setup steps, trusted external process-event adapter setup, the files you set, and harness support.
- [docs/extension-bindings.md](docs/extension-bindings.md) - maintainer architecture for the narrow trusted external `process-event-adapter/1` package, binding, handshake, and evidence boundary.
- [docs/remote-secondmates.md](docs/remote-secondmates.md) - current setup, routing, transfer, recovery, and safety behavior for whole-home remote second mates.
- [docs/calm.md](docs/calm.md) - current `/calm` behavior on Pi and Claude Code and its supported presentation limits.
- [docs/voice-relay.md](docs/voice-relay.md) - the optional spoken interface: setup on both machines, measured round-trip cost, what a spoken answer may read, and what this build does not do yet.
- [docs/fleet-ledger.md](docs/fleet-ledger.md) - the opt-in activity ledger outside tools can read to follow a home's tasks, and its record contract.
- [docs/wedge-alarm.md](docs/wedge-alarm.md) - configure the active alert for an away-mode escalation delivery that gets stuck.
- [docs/tmux-backend.md](docs/tmux-backend.md) - current setup and limits for the tmux reference backend.
- [docs/herdr-backend.md](docs/herdr-backend.md) - current setup, CI coverage, safety boundaries, and limits for the Herdr backend.
- [docs/zellij-backend.md](docs/zellij-backend.md) - current setup and limits for the experimental Zellij backend.
- [docs/orca-backend.md](docs/orca-backend.md) - current setup and limits for the experimental Orca backend.
- [docs/cmux-backend.md](docs/cmux-backend.md) - current setup, socket security, and limits for the experimental cmux backend.
- [docs/codex-app-backend.md](docs/codex-app-backend.md) - the current blocked Codex App backend boundary and rollout contract.
- [docs/verification/runtime-backends.md](docs/verification/runtime-backends.md) - active maintainer verification for runtime backend guarantees.
- [docs/gerrit-forge-integration.md](docs/gerrit-forge-integration.md) - maintainer architecture for the forge axis: why change-shaped review is not a forge variant, the mode/forge/shape composition test, and where responsibility for forge mechanics sits.
- [docs/gitlab-merge-watch.md](docs/gitlab-merge-watch.md) - maintainer verification for watching and merging GitLab merge requests on arbitrary instances.
- [docs/gerrit-change-watch.md](docs/gerrit-change-watch.md) - maintainer verification for watching Gerrit changes read-only, and why the merge path refuses one.
- [docs/forgejo-tea-integration.md](docs/forgejo-tea-integration.md) - maintainer verification for watching and merging Forgejo/Gitea pull requests via `tea`.
- [docs/turnend-guard.md](docs/turnend-guard.md) - the primary session's current "no turn ends blind" backstop, scope, loop safety, and compatibility limits.
- [docs/verification/supervision.md](docs/verification/supervision.md) - active maintainer verification for session-start, guard, continuity, and wedge integrations.
- [docs/supervision-protocols/](docs/supervision-protocols/) - rendered primary-harness watcher protocols for Claude, Codex, OpenCode, Pi and `pi-signed`, omp, Grok, Cursor, and unknown harness fallback.
- [docs/scripts.md](docs/scripts.md) - the `bin/` toolbelt reference.
- [docs/documentation-audiences.md](docs/documentation-audiences.md) - documentation audiences and the machine-checked placement boundary.
- [`AGENTS.md`](AGENTS.md) - the supervisor contract, role boundary, and routing index for conditional procedures.
- [CONTRIBUTING.md](CONTRIBUTING.md) - how to contribute, including the dev/test commands.

## Contributing

Contributions are welcome - see [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, repo conventions, and how to run the tests.

## License

MIT - see [LICENSE](LICENSE).

## Star History

<a href="https://www.star-history.com/?repos=kunchenguid%2Ffirstmate&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=kunchenguid/firstmate&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=kunchenguid/firstmate&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=kunchenguid/firstmate&type=date&legend=top-left" />
 </picture>
</a>
````

</reference_document>

### openclaw-readme

<reference_document id="openclaw-readme" path="/home/kevin/coding/openclaw/README.md" sha256="8953b3062a613e562d2038fc53053aad440cd60a6ff4458e95e1ad7be2c982c4">

````markdown
# OpenClaw Job Ops POC

This repo is a greenfield proof of concept for a private job-operations assistant built on top of OpenClaw. OpenClaw is treated here as the runtime, workspace, channel bridge, automation ingress, and tool surface. The product in this repo is the job-ingestion + review + drafting system that runs through OpenClaw.

The POC is intentionally fixture-first. It can ingest replayable Indeed and LinkedIn alert fixtures, normalize and dedupe leads, evaluate Toronto location policy for `M1E 4V4`, choose a resume lane, draft application packets without inventing experience, derive a Discord review-thread plan from the canonical DB, run a browser-backed Indeed search sync that posts newly prospective leads into Discord, and run a browser-backed X/Twitter AI news sync that stores and delivers high-signal OpenAI/Codex/Claude/Anthropic and vibe-coding updates.

## What Is Implemented

- OpenClaw-oriented architecture and setup docs in [`docs/openclaw-foundation.md`](/home/kevin/coding/openclaw/docs/openclaw-foundation.md), [`docs/openclaw-architecture.md`](/home/kevin/coding/openclaw/docs/openclaw-architecture.md), and [`docs/openclaw-setup.md`](/home/kevin/coding/openclaw/docs/openclaw-setup.md)
- Project-managed OpenClaw workspace assets under [`openclaw-workspace/`](/home/kevin/coding/openclaw/openclaw-workspace)
- Example OpenClaw config in [`config/openclaw.example.json5`](/home/kevin/coding/openclaw/config/openclaw.example.json5)
- Example Indeed alert config in [`config/indeed-alerts.example.json`](/home/kevin/coding/openclaw/config/indeed-alerts.example.json)
- Example X news config in [`config/twitter-news.example.json`](/home/kevin/coding/openclaw/config/twitter-news.example.json)
- Fixture-driven ingest pipeline and SQLite persistence under [`src/`](/home/kevin/coding/openclaw/src)
- Browser-backed Indeed sync path with persistent OpenClaw browser profiles, blocked-page detection, sync-run audit records, and Discord feed delivery suppression
- Browser-backed X news sync path with authenticated following/timeline scraping, internal watchlist discovery, sync-run audit records, and Discord delivery suppression
- Critical workflow tests under [`tests/`](/home/kevin/coding/openclaw/tests)

## What Is Scaffolded

- OpenClaw Discord routing and slash-skill operator workflow
- OpenClaw Gmail Pub/Sub hook mapping path
- Gateway validation path with isolated config and workspace

These are documented and locally verifiable, but not live-tested without secrets.

## Quick Start

```bash
pnpm install
pnpm replay:fixtures
pnpm review:state
pnpm test
```

By default the CLI writes the canonical SQLite DB to `data/job-ops.sqlite`.

## Setup

Install OpenClaw first if it is not already available:

```bash
curl -fsSL https://openclaw.ai/install.sh | bash -s -- --no-onboard
```

If the installer binary is not on `PATH` in a new shell, export the path noted by the installer:

```bash
export PATH="/home/kevin/.local/share/fnm/node-versions/v22.15.0/installation/bin:$PATH"
```

Install repo dependencies and validate the local POC:

```bash
pnpm install
pnpm test
```

Create an isolated OpenClaw config for this repo:

```bash
mkdir -p .openclaw-dev
cp config/openclaw.example.json5 .openclaw-dev/openclaw.json
chmod 700 .openclaw-dev
chmod 600 .openclaw-dev/openclaw.json
```

Validate the config against the installed OpenClaw schema:

```bash
openclaw config validate --json
```

Load-check the workspace skills:

```bash
openclaw skills list
```

These `openclaw` commands assume `OPENCLAW_STATE_DIR` and `OPENCLAW_CONFIG_PATH` are already exported for this repo, as shown in [`docs/openclaw-setup.md`](/home/kevin/coding/openclaw/docs/openclaw-setup.md).

For live Discord/Gmail work, replace the placeholder values in [`config/openclaw.example.json5`](/home/kevin/coding/openclaw/config/openclaw.example.json5). For direct Indeed sync, copy [`config/indeed-alerts.example.json`](/home/kevin/coding/openclaw/config/indeed-alerts.example.json) to `config/indeed-alerts.json`, replace the placeholder Discord target with the real feed channel, and keep the browser profile/timeouts unless you have a reason to tune them. The example alert also enables `auth.mode: "pass"` so the sync can recover from Indeed sign-in redirects by reading machine-local credentials from `pass`. For X news, copy [`config/twitter-news.example.json`](/home/kevin/coding/openclaw/config/twitter-news.example.json) to `config/twitter-news.json`, keep the seed handle as `Kev_Mok` unless you want a different graph root, and log into X once in the configured OpenClaw browser profile before the first sync.

## How To Use

The fixture-first workflow is:

1. Replay the sample alert inbox into the canonical DB.
2. Inspect the rebuilt shortlist and per-job review threads.
3. Open a lead, review the chosen resume lane and draft packet.
4. Record approval, rejection, notes, resume changes, or manual-apply status.

Replay and inspect:

```bash
pnpm replay:fixtures -- --db data/fresh.sqlite
pnpm review:state -- --db data/fresh.sqlite
```

Inspect one lead:

```bash
pnpm show:lead -- --db data/fresh.sqlite --lead-id maple-systems-junior-python-developer
pnpm draft:packet -- --db data/fresh.sqlite --lead-id maple-systems-junior-python-developer
```

Apply operator actions:

```bash
pnpm approve:job -- --db data/fresh.sqlite --lead-id maple-systems-junior-python-developer
pnpm reject:job -- --db data/fresh.sqlite --lead-id redwood-cloud-principal-solutions-architect --reason "US-only remote and seniority mismatch"
pnpm note:job -- --db data/fresh.sqlite --lead-id nimbus-ops-it-support-analyst --note "Office location needs manual confirmation"
pnpm resume:job -- --db data/fresh.sqlite --lead-id velocity-staffing-cloud-support-associate --resume it-support-aws
pnpm apply-status:job -- --db data/fresh.sqlite --lead-id maple-systems-junior-python-developer --status applied_manually
```

Direct Indeed sync:

```bash
cp config/indeed-alerts.example.json config/indeed-alerts.json
pnpm indeed:auth:set -- --config config/indeed-alerts.json --alert-id call-centre-canada-remote --username you@example.com
pnpm sync:indeed -- --db data/job-ops.sqlite --config config/indeed-alerts.json --alert-id call-centre-canada-remote
```

The sync uses OpenClaw browser automation with a persistent browser profile and browser-managed cookies/storage. Before it opens or waits on any page, it checks `openclaw status --json` and fails fast with a gateway/browser-state error if the local runtime is unhealthy. If Indeed redirects the run to sign-in, the fetcher reuses the saved browser session first and then falls back to the configured `pass` entries when it needs to re-authenticate. If Indeed still returns a Cloudflare interstitial instead of usable job HTML, the sync fails loudly and records the blocked run in SQLite instead of treating it as an empty result set.

Direct X news sync:

```bash
cp config/twitter-news.example.json config/twitter-news.json
pnpm sync:x-news -- --db data/job-ops.sqlite --config config/twitter-news.json --list ai-alpha
pnpm brief:x-news -- --db data/job-ops.sqlite --config config/twitter-news.json --list ai-alpha --hours 24
pnpm watchlist:x-news -- --db data/job-ops.sqlite --config config/twitter-news.json --list ai-alpha
```

The X sync reuses the same OpenClaw browser runtime and expects a logged-in X session in the configured browser profile. It seeds from `@Kev_Mok`'s following graph, auto-adds strong discovery candidates to an internal watchlist, and suppresses duplicate Discord deliveries per target and post.

Optional OpenClaw runtime checks with the isolated config:

```bash
openclaw health --json

openclaw status --json
```

The current repo treats SQLite state as canonical. Discord review state is meant to be rebuilt from DB records, and final application submission remains manual.

## Useful Commands

```bash
pnpm replay:fixtures
pnpm review:state
pnpm show:lead -- --lead-id maple-systems-junior-python-developer
pnpm approve:job -- --lead-id maple-systems-junior-python-developer
pnpm note:job -- --lead-id maple-systems-junior-python-developer --note "Manual recruiter follow-up needed"
pnpm resume:job -- --lead-id maple-systems-junior-python-developer --resume aws-python
pnpm apply-status:job -- --lead-id maple-systems-junior-python-developer --status applied_manually
pnpm draft:packet -- --lead-id maple-systems-junior-python-developer
pnpm indeed:auth:set -- --config config/indeed-alerts.json --alert-id call-centre-canada-remote --username you@example.com
pnpm sync:indeed -- --config config/indeed-alerts.json --alert-id call-centre-canada-remote
pnpm sync:x-news -- --config config/twitter-news.json --list ai-alpha
pnpm brief:x-news -- --config config/twitter-news.json --list ai-alpha --hours 24
pnpm watchlist:x-news -- --config config/twitter-news.json --list ai-alpha
```

## Status

- Implemented locally: fixture replay, normalization, dedupe, location policy, resume routing, draft packets, DB state, Discord review projection, browser-backed Indeed sync, browser-backed X news sync with internal watchlist discovery, and tests.
- Scaffolded but not live-tested end-to-end: Discord bot connectivity, Gmail Pub/Sub watch delivery, live gateway run with external model/provider secrets, and successful Indeed fetches beyond Cloudflare interstitial handling.
- Deferred intentionally: auto-apply flows, full browser automation for all leads before first-pass filtering, multi-tenant abstractions.
````

</reference_document>

### openclaw-architecture

<reference_document id="openclaw-architecture" path="/home/kevin/coding/openclaw/docs/openclaw-architecture.md" sha256="bd9879e53509d9dc474ea877b9ccfe311cf968df68f931856076288a2f0776bd">

````markdown
# OpenClaw Architecture

## Component Layout

- [`src/core/`](/home/kevin/coding/openclaw/src/core)
  - Parses raw alert fixtures and browser-extracted Indeed HTML
  - Parses rendered X/Twitter following and timeline HTML
  - Evaluates location policy for `M1E 4V4`
  - Infers job family, risk flags, and resume lane
  - Generates draft packets without inventing experience
- [`src/db/store.ts`](/home/kevin/coding/openclaw/src/db/store.ts)
  - SQLite-backed canonical state
  - Stores job leads, ingest events, review events, sync runs, and Discord deliveries
  - Stores tracked X news accounts, posts, sync runs, and Discord deliveries for news digests
- [`src/discord/review-plan.ts`](/home/kevin/coding/openclaw/src/discord/review-plan.ts)
  - Rebuilds Discord shortlist and thread state from DB records
- [`openclaw-workspace/`](/home/kevin/coding/openclaw/openclaw-workspace)
  - OpenClaw workspace instructions and operator skills
- [`config/openclaw.example.json5`](/home/kevin/coding/openclaw/config/openclaw.example.json5)
  - Example OpenClaw config for gateway, hooks, Discord, and workspace routing

## End-To-End Flow

1. Fixture replay, browser-backed Indeed sync, browser-backed X/Twitter news sync, or future Gmail Pub/Sub produces inbound alert content.
2. The parser converts provider-specific alert content into structured lead candidates.
3. The policy layer evaluates:
   - remote Canada eligibility
   - `< 20 km` office constraint for hybrid/on-site
   - vague location fallback to `needs_review`
   - risk flags for U.S.-only remote, staffing spam, seniority mismatch, and suspicious language
4. The routing layer picks the best existing resume variant from the allowed list.
5. The drafting layer generates a packet constrained to supported resume evidence.
6. SQLite stores the canonical lead plus ingest and review events.
7. Discord feed/thread state is rebuilt from SQLite, not from chat memory.
8. Final application submission remains manual.

## Data Model

- `job_leads`
  - Canonical record per duplicate key
  - Includes score, policy outcome, resume match, and draft packet
- `ingest_events`
  - Preserves each source alert that touched a lead
- `review_events`
  - Preserves approval, rejection, notes, and apply-status changes
- `sync_runs`
  - Preserves direct Indeed sync attempts, counts, and failure reasons
- `discord_deliveries`
  - Preserves which candidate leads were already announced into each Discord target
- `x_news_tracked_accounts`
  - Preserves the internal X watchlist seeded from `@Kev_Mok` following plus auto-added discovery accounts
- `x_news_posts`
  - Preserves normalized X posts, matched topic tags, and ranking scores
- `x_news_sync_runs`
  - Preserves X sync attempts, crawl counts, auto-added watchlist accounts, and failure reasons
- `x_news_discord_deliveries`
  - Preserves which X posts were already announced into each Discord target

This satisfies the repo requirement that DB state is canonical and Discord state is reconstructible.

## Why No Plugin Yet

OpenClaw plugins are appropriate when the runtime needs a structured DB tool or deterministic RPC surface. For this first POC, the simpler path is:

- use OpenClaw workspace skills as the operator entry points
- have those skills call the repo CLI
- keep the domain logic inside the repo, not inside free-form prompts

That keeps the first version small and reversible. If this POC graduates into a live Discord/Gmail deployment, the next likely upgrade is a narrow plugin that exposes structured lead lookup and review mutations.
````

</reference_document>

### resume-master-variants

<reference_document id="resume-master-variants" path="/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md" sha256="09be70ca587132d0069a56e421d4d96811d0d0204f12c1a096414a755a94f36e">

````markdown
# Kevin Mok - Master Resume Variants

Prepared November 5, 2026. This master contains 25 complete, independently copyable resume drafts: all 14 existing variant IDs, six proposed technical categories, and five further evidence-supported options.

These are alternative application drafts, not a claim that every specialty is equally strong. Start with Web Development, Developer Tools / Platform Engineering, or Python. Use the narrower variants when a posting matches their demonstrated work. No posting was supplied, so there is no employer-specific qualification assessment.

## How to use this file

1. Choose a variant in the index and read its scope note.
2. Copy only the text inside its `markdown` block into the resume editor. Every block includes contact, summary, experience, projects where useful, skills, and education.
3. Keep the source map and scope notes outside the application resume.
4. Verify retained source-only AWS and employment entries before applying, and use the portfolio PDF workflow to render and inspect the final page.

The 25 drafts are integrated into the portfolio through `lib/resume-master-variants.mjs` and `lib/resume-data.ts`, with matching selector entries and PDF destinations. This Markdown remains the evidence/reference snapshot; editing it alone does not update live copy or PDFs. Use the generation, calibration and validation workflow after live edits. ATS performance has not been established.

## Evidence rules and unresolved source facts

- **Approved contribution evidence:** `gpt-bullet-bank.md`, audited against public refs on November 4, 2026. Every new repository claim uses a listed candidate ID. One shortened bullet maps to one source; no candidates are combined.
- **Retained source statements:** `SRC-*` IDs in this document identify existing statements from `resume-data.ts`. They are not approved bank IDs. Red Hat engineering claims, limited AWS practice, and marketplace responsibilities are kept distinguishable from bank-backed contributions. The AWS practice bullets are copied verbatim from the restrained engineering entry, not the older percentage-heavy AWS project.
- **Employment boundaries:** freelance labels are used only where `resume-data.ts` explicitly establishes them. Other repositories remain Projects. Code ownership, account ownership, and commits are not treated as proof of sole ownership, independent manual authorship, customers, deployment, or revenue.
- **Red Hat role:** all drafts use the PDF-aligned Cloud/Software Engineer Intern entry, May 2020 - Aug 2021. The source also contains a separate Technical Support Engineer Intern entry with different dates. Its title, chronology, ticket counts, and outcome percentages are not copied into these drafts pending confirmation.
- **Education:** the engineering source and reference PDF agree on 2019 - 2024. A customer-support object says 2020 - 2025; that conflict remains open. The PDF-aligned dates are retained throughout, not reconciled by guesswork.
- **Historical project dates:** Spotify bullets use their selected historical commit dates. The conflicting legacy 2024 Spotify entry and Rarity Surf date variants are not used. Project dates indicate the selected contribution evidence, not uninterrupted employment.
- **Marketplace:** the owner-operator identity and July 2025 - Present date come from the reference source. Confirm ongoing status before use. The source-only summaries remove unverified revenue, transaction-size, vouch, profit-growth, reconciliation, and dispute-rate numbers.
- **AI scope:** Whisper is speech-transcription integration. Codex analytics and OpenClaw review tooling do not establish LLM API integration, RAG, model training, evaluation infrastructure, or autonomous agent orchestration.
- **Test scope:** some candidates reference added tests or regression fixtures. The source audit inspected those files; this resume task did not execute the software. No test-pass, coverage, or production reliability claims are added.
- **Web checks:** public searches did not independently resolve the targeted repositories or verify the selected commits. The supplied bank remains the contribution source; unrelated search results are not used.

## Variant index

| ID | Variant | Origin | Evidence fit | Focus |
|---|---|---|---|---|
| [ai-web-dev](#ai-web-dev) | AI + Web Dev | Existing | Narrow AI scope | Junior full-stack roles that value AI workflow tooling. |
| [web-dev](#web-dev) | Web Development | Existing | Strong fit | Junior frontend/full-stack application roles. |
| [ai-agentic](#ai-agentic) | AI/Agentic | Existing | Narrow AI scope | Junior developer-tools roles around coding agents and review workflows. |
| [aws](#aws) | AWS/Cloud | Existing | Review AWS practice | Junior cloud/infrastructure roles with room for hands-on learning. |
| [python](#python) | Python | Existing | Strong fit | Junior Python backend and automation roles. |
| [aws-web-dev](#aws-web-dev) | AWS + Web Dev | Existing | Review AWS practice | Junior web roles with infrastructure responsibilities. |
| [aws-python](#aws-python) | AWS + Python | Existing | Review AWS practice | Junior Python/cloud automation roles. |
| [web-dev-django](#web-dev-django) | Python + Django | Existing | Historical framework evidence | Junior Django/backend roles accepting historical project evidence. |
| [python-nerdwallet](#python-nerdwallet) | Python · AI Automation Sample | Existing | Existing tailored sample | Preserved employer-specific sample; re-tailor against a supplied posting. |
| [it-support](#it-support) | IT Support | Existing | Transferable support fit | Technical support roles valuing Linux, documentation, and service investigation. |
| [it-support-sql](#it-support-sql) | IT Support + SQL | Existing | Transferable support fit | Application support roles involving relational data and import troubleshooting. |
| [it-support-aws](#it-support-aws) | IT Support + AWS | Existing | Review AWS and support scope | Junior cloud-support roles accepting practice-based AWS exposure. |
| [sales](#sales) | Sales | Existing | Transferable sales fit | Customer-facing digital-goods sales and entry-level sales operations. |
| [call-centre](#call-centre) | Call Centre | Existing | Transferable service fit | Entry-level customer service roles with training on phone and queue systems. |
| [backend-api](#backend-api) | Backend / API Engineering | Proposed | Strong fit | Junior Python/TypeScript backend and API roles. |
| [developer-tools](#developer-tools) | Developer Tools / Platform Engineering | Proposed | Strong fit | Junior CLI, developer productivity, and platform tooling roles. |
| [automation-data](#automation-data) | Automation / Data Pipelines | Proposed | Strong fit | Junior automation, ingestion, and data-tooling roles. |
| [cloud-native](#cloud-native) | Cloud Native / Kubernetes | Proposed | Reference-led specialty | Junior cloud-native engineering roles involving Go operators and Helm. |
| [frontend](#frontend) | Frontend Engineering | Proposed | Strong fit | Junior React/TypeScript interface roles. |
| [applied-ai](#applied-ai) | Applied AI / LLM Integration | Proposed | Limited applied-AI fit | Web/automation roles integrating transcription or assisting an AI-focused team. |
| [qa-automation](#qa-automation) | QA / Test Automation | Additional | Adjacent junior fit | Junior quality engineering roles emphasizing validation and regression fixtures. |
| [browser-extensions](#browser-extensions) | Browser Extension Development | Additional | Focused project fit | Junior JavaScript/browser integration roles or extension contracts. |
| [linux-self-hosting](#linux-self-hosting) | Linux / Self-Hosted Infrastructure | Additional | Focused project fit | Junior Linux operations, hosting, and automation roles. |
| [support-automation](#support-automation) | Support Automation Engineering | Additional | Adjacent junior fit | Technical support tooling and workflow automation roles. |
| [technical-documentation](#technical-documentation) | Developer Documentation / Technical Writing | Additional | Adjacent junior fit | Junior developer documentation and technical enablement roles. |

## Category overlap

Web Development and Frontend Engineering share a base; choose the former for APIs/content integration and the latter for interactive UI/state. Python, Backend / API Engineering, and Automation / Data Pipelines share language and workflow evidence but emphasize different responsibilities. Developer Tools and AI/Agentic overlap; the agentic draft remains explicitly scoped to coding-session and review tooling. AWS combinations use the same limited practice evidence and should not multiply claimed cloud depth. The employer-specific Python sample retains its existing ID but is not a new general category. Support, sales, and call-centre drafts are separate from the engineering variants.

## Length comparison

The supplied benchmark is one US Letter page with 11 bullets, about 172 bullet words, and about 265 total words. Recounting the reference PDF with the convention below gives 11 bullets, 172 bullet words, and 260 total words. The table counts each complete resume block only, including contact, summary, headings, technology labels, skills, and education; metadata and source maps are excluded.

Convention: count whitespace-delimited visible tokens containing at least one ASCII letter or digit. Markdown markers, standalone punctuation, and bullet markers are excluded. Hyphenated words, emails, URLs, and dotted names count as one token. Each bullet must have 12-28 words; 12-22 is preferred. A shorter sales or service resume is intentional rather than padded with technical claims.

| Variant | Bullets | Bullet words | Total words | Bullet range |
|---|---:|---:|---:|---:|
| Reference PDF | 11 | 172 | 260 | Reference |
| [AI + Web Dev](#ai-web-dev) | 11 | 160 | 252 | 13-17 |
| [Web Development](#web-dev) | 11 | 168 | 265 | 13-18 |
| [AI/Agentic](#ai-agentic) | 10 | 156 | 249 | 13-18 |
| [AWS/Cloud](#aws) | 9 | 131 | 216 | 12-16 |
| [Python](#python) | 11 | 170 | 261 | 13-17 |
| [AWS + Web Dev](#aws-web-dev) | 10 | 145 | 244 | 12-17 |
| [AWS + Python](#aws-python) | 9 | 136 | 234 | 13-16 |
| [Python + Django](#web-dev-django) | 11 | 168 | 260 | 13-17 |
| [Python · AI Automation Sample](#python-nerdwallet) | 10 | 147 | 242 | 13-17 |
| [IT Support](#it-support) | 9 | 139 | 229 | 13-17 |
| [IT Support + SQL](#it-support-sql) | 9 | 135 | 229 | 13-16 |
| [IT Support + AWS](#it-support-aws) | 9 | 135 | 230 | 13-17 |
| [Sales](#sales) | 8 | 114 | 198 | 13-16 |
| [Call Centre](#call-centre) | 7 | 100 | 183 | 13-16 |
| [Backend / API Engineering](#backend-api) | 11 | 173 | 270 | 13-17 |
| [Developer Tools / Platform Engineering](#developer-tools) | 10 | 155 | 251 | 13-17 |
| [Automation / Data Pipelines](#automation-data) | 10 | 158 | 250 | 13-17 |
| [Cloud Native / Kubernetes](#cloud-native) | 10 | 148 | 228 | 12-17 |
| [Frontend Engineering](#frontend) | 10 | 155 | 254 | 13-18 |
| [Applied AI / LLM Integration](#applied-ai) | 10 | 152 | 248 | 13-18 |
| [QA / Test Automation](#qa-automation) | 10 | 149 | 246 | 13-17 |
| [Browser Extension Development](#browser-extensions) | 11 | 166 | 265 | 13-17 |
| [Linux / Self-Hosted Infrastructure](#linux-self-hosting) | 10 | 154 | 249 | 13-17 |
| [Support Automation Engineering](#support-automation) | 10 | 154 | 244 | 13-18 |
| [Developer Documentation / Technical Writing](#technical-documentation) | 8 | 124 | 218 | 13-17 |

---

<a id="ai-web-dev"></a>

## 01. AI + Web Dev (`ai-web-dev`)

**Origin:** Existing. **Evidence fit:** Narrow AI scope.

**Use for:** Junior full-stack roles that value AI workflow tooling.

**Scope / gaps:** AI evidence covers transcription and coding-session tooling. It does not establish LLM application development or autonomous agent orchestration.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer combining TypeScript web applications, Python session analytics, and local Whisper transcription workflows.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Built a typed Directus content provider, validating CMS posts and media against the application content model.
- Validated contact submissions with Zod, returning structured API responses with optional database persistence.
- Automated local Whisper transcription with dated output paths, skipping existing transcripts during repeated runs.

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Merged overlapping session intervals and subtracted recorded waits to avoid double-counting concurrent work.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.

## Skills

TypeScript, JavaScript, React, Next.js, Node.js, Python, SQLite, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |
| Toronto Zoo Blog | [R127-B01](#source-r127-b01), [R127-B03](#source-r127-b03), [R127-B08](#source-r127-b08) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B01](#source-r111-b01), [R111-B04](#source-r111-b04) |

**Actual length:** 11 bullets; 160 bullet words; 252 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="web-dev"></a>

## 02. Web Development (`web-dev`)

**Origin:** Existing. **Evidence fit:** Strong fit.

**Use for:** Junior frontend/full-stack application roles.

**Scope / gaps:** No measured production traffic, conversion improvement, or user-growth claim is supported.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Web developer building typed React interfaces, Next.js content integrations, and validated API workflows.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Built a typed Directus content provider, validating CMS posts and media against the application content model.
- Validated contact submissions with Zod, returning structured API responses with optional database persistence.
- Added token-protected cache revalidation with validated payloads, allowing authorized API requests to invalidate selected Next.js cache entries.

### Portfolio and Resume Pipeline | Jan - Oct 2026

Next.js, React, TypeScript, Node.js, headless Chrome

- Implemented resume rendering from typed data and reusable React sections, applying document typography and print rules.
- Built an academic-record explorer with typed course data, filter controls, and sortable columns for subject and year views.
- Automated resume PDF generation with headless Chrome, constructing render URLs and waiting for the local Next.js server.

## Skills

TypeScript, JavaScript, React, Next.js, Node.js, Zod, Git, Linux, Docker

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |
| Toronto Zoo Blog | [R127-B01](#source-r127-b01), [R127-B03](#source-r127-b03), [R127-B04](#source-r127-b04) |
| Portfolio and Resume Pipeline | [R085-B01](#source-r085-b01), [R085-B05](#source-r085-b05), [R085-B02](#source-r085-b02) |

**Actual length:** 11 bullets; 168 bullet words; 265 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="ai-agentic"></a>

## 03. AI/Agentic (`ai-agentic`)

**Origin:** Existing. **Evidence fit:** Narrow AI scope.

**Use for:** Junior developer-tools roles around coding agents and review workflows.

**Scope / gaps:** An agent-adjacent devtools draft. The selected candidates establish data and review tooling, not model training or LLM orchestration.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer building local coding-session analytics and inspectable job-review workflows with persisted state and explicit human review.

## Projects

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.
- Added token reports grouped by model, session, and directory, separating observed usage from estimated API-equivalent costs.

### OpenClaw Job Operations | Mar 2026

TypeScript, Node.js, SQLite, OpenClaw

- Built fixture-driven ingestion with normalized duplicate keys and SQLite upserts, retaining source and review information for job leads.
- Preserved manual approval and application states when duplicate job evidence arrived, preventing ingestion from resetting review decisions.
- Added resume-variant routing against a local catalog, recording candidate fit and evidence gaps for human review.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Skills

Python, TypeScript, Node.js, SQLite, JSONL, OpenClaw, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B04](#source-r111-b04), [R111-B06](#source-r111-b06) |
| OpenClaw Job Operations | [R082-B01](#source-r082-b01), [R082-B03](#source-r082-b03), [R082-B04](#source-r082-b04) |
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |

**Actual length:** 10 bullets; 156 bullet words; 249 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="aws"></a>

## 04. AWS/Cloud (`aws`)

**Origin:** Existing. **Evidence fit:** Review AWS practice.

**Use for:** Junior cloud/infrastructure roles with room for hands-on learning.

**Scope / gaps:** AWS practice bullets are retained verbatim from the reference source, outside the approved bank. Confirm that source before applying. No AWS scale, uptime, cost, or certification claim is made.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer with Kubernetes operator contributions, self-hosted service configuration, and AWS EC2/Terraform infrastructure practice.

## Experience

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Implemented Helm deployment templates and configuration for PostgreSQL, Kafka, and Prometheus integration.
- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### AWS Infrastructure Practice | May - Jun 2024

AWS EC2, Terraform, Docker, Kubernetes

- Configured Terraform provisioning for an AWS EC2 t2.micro instance, including instance naming and IP/ID outputs.
- Organized declarative infrastructure configuration into provider settings, variables, and outputs to expose instance details after provisioning.

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Defined Nginx virtual hosts for personal sites and hosted services, mapping configured domains to service routes.
- Added Docker Compose configuration and matching Nginx routing for a blog hosted on a VPS.
- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.

## Skills

AWS EC2 and Terraform (practice), Kubernetes, Helm, Docker, Nginx, Go, Linux, Bash, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Red Hat | [SRC-RH-02](#source-src-rh-02), [SRC-RH-03](#source-src-rh-03), [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| AWS Infrastructure Practice | [SRC-AWS-01](#source-src-aws-01), [SRC-AWS-02](#source-src-aws-02) |
| Self-Hosted Infrastructure | [R031-B01](#source-r031-b01), [R031-B02](#source-r031-b02), [R031-B03](#source-r031-b03) |

**Actual length:** 9 bullets; 131 bullet words; 216 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="python"></a>

## 05. Python (`python`)

**Origin:** Existing. **Evidence fit:** Strong fit.

**Use for:** Junior Python backend and automation roles.

**Scope / gaps:** Django project dates reflect historical implementation evidence; no recent production Django operation is inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Python developer building incremental ingestion, session accounting, asynchronous workflows, and historical Django data import tools.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Implemented marketplace listing state transitions with invalid-transition rejection, separating lifecycle rules from Discord command presentation.
- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.
- Implemented customer, staff, and developer permission tiers, applying command checks and fallbacks for unconfigured role mappings.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Merged overlapping session intervals and subtracted recorded waits to avoid double-counting concurrent work.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.

### Spotify Library Dashboard | Nov 2018

Python, Django, PostgreSQL

- Implemented listening-history CSV upload and server-side import, converting exported play records into database-backed dashboard history.
- Added incremental listening-history ingestion after the latest stored event, avoiding repeated insertion of previously imported records.
- Added a Django management command that runs the existing history importer through a repeatable administrative entry point.

## Skills

Python, SQLite, Django, PostgreSQL, asyncio, JSONL, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B01](#source-r100-b01), [R100-B03](#source-r100-b03), [R100-B07](#source-r100-b07) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B01](#source-r111-b01), [R111-B04](#source-r111-b04) |
| Spotify Library Dashboard | [R096-B03](#source-r096-b03), [R096-B04](#source-r096-b04), [R096-B06](#source-r096-b06) |

**Actual length:** 11 bullets; 170 bullet words; 261 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="aws-web-dev"></a>

## 06. AWS + Web Dev (`aws-web-dev`)

**Origin:** Existing. **Evidence fit:** Review AWS practice.

**Use for:** Junior web roles with infrastructure responsibilities.

**Scope / gaps:** AWS practice is a retained source-only entry pending bank review. Web, AWS, and Kubernetes evidence must not be presented as one verified production deployment.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Web developer combining TypeScript/Next.js delivery with Kubernetes contributions and AWS EC2/Terraform infrastructure practice.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Implemented Helm deployment templates and configuration for PostgreSQL, Kafka, and Prometheus integration.

## Projects

### AWS Infrastructure Practice | May - Jun 2024

AWS EC2, Terraform, Docker, Kubernetes

- Configured Terraform provisioning for an AWS EC2 t2.micro instance, including instance naming and IP/ID outputs.
- Organized declarative infrastructure configuration into provider settings, variables, and outputs to expose instance details after provisioning.

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Built a typed Directus content provider, validating CMS posts and media against the application content model.
- Validated contact submissions with Zod, returning structured API responses with optional database persistence.
- Added token-protected cache revalidation with validated payloads, allowing authorized API requests to invalidate selected Next.js cache entries.

## Skills

TypeScript, React, Next.js, Node.js, AWS EC2 and Terraform (practice), Kubernetes, Docker, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-02](#source-src-rh-02), [SRC-RH-03](#source-src-rh-03) |
| AWS Infrastructure Practice | [SRC-AWS-01](#source-src-aws-01), [SRC-AWS-02](#source-src-aws-02) |
| Toronto Zoo Blog | [R127-B01](#source-r127-b01), [R127-B03](#source-r127-b03), [R127-B04](#source-r127-b04) |

**Actual length:** 10 bullets; 145 bullet words; 244 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="aws-python"></a>

## 07. AWS + Python (`aws-python`)

**Origin:** Existing. **Evidence fit:** Review AWS practice.

**Use for:** Junior Python/cloud automation roles.

**Scope / gaps:** AWS source-only practice needs confirmation. No Boto3, Lambda, managed data platform, or production cloud-automation experience is added.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Python developer combining incremental data tooling with Kubernetes engineering context and AWS EC2/Terraform infrastructure practice.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Implemented marketplace listing state transitions with invalid-transition rejection, separating lifecycle rules from Discord command presentation.
- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.

## Projects

### AWS Infrastructure Practice | May - Jun 2024

AWS EC2, Terraform, Docker, Kubernetes

- Configured Terraform provisioning for an AWS EC2 t2.micro instance, including instance naming and IP/ID outputs.
- Organized declarative infrastructure configuration into provider settings, variables, and outputs to expose instance details after provisioning.

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Merged overlapping session intervals and subtracted recorded waits to avoid double-counting concurrent work.
- Added a reconciliation scheduler that preserves unfinished ingestion across bounded scan cycles and notification-driven background updates.

## Skills

Python, SQLite, AWS EC2 and Terraform (practice), Kubernetes, Docker, Linux, Bash, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B01](#source-r100-b01), [R100-B03](#source-r100-b03) |
| Red Hat | [SRC-RH-02](#source-src-rh-02), [SRC-RH-04](#source-src-rh-04) |
| AWS Infrastructure Practice | [SRC-AWS-01](#source-src-aws-01), [SRC-AWS-02](#source-src-aws-02) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B01](#source-r111-b01), [R111-B08](#source-r111-b08) |

**Actual length:** 9 bullets; 136 bullet words; 234 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="web-dev-django"></a>

## 08. Python + Django (`web-dev-django`)

**Origin:** Existing. **Evidence fit:** Historical framework evidence.

**Use for:** Junior Django/backend roles accepting historical project evidence.

**Scope / gaps:** Django dates are historical. Rarity Surf and its GraphQL claims are excluded because that project is absent from the approved bank.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Python developer with Django ingestion and relational history modeling, plus recent asynchronous marketplace and session-analysis tooling.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Implemented marketplace listing state transitions with invalid-transition rejection, separating lifecycle rules from Discord command presentation.
- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.
- Implemented customer, staff, and developer permission tiers, applying command checks and fallbacks for unconfigured role mappings.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Spotify Library Dashboard | Jun - Nov 2018

Python, Django, PostgreSQL

- Separated Django login, API, and graph modules, preserving library scanning and authentication through dedicated URLs and views.
- Implemented listening-history CSV upload and server-side import, converting exported play records into database-backed dashboard history.
- Added incremental listening-history ingestion after the latest stored event, avoiding repeated insertion of previously imported records.
- Introduced relational history entries linking users, tracks, and play timestamps to retain structured listening events.

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Merged overlapping session intervals and subtracted recorded waits to avoid double-counting concurrent work.

## Skills

Python, Django, PostgreSQL, SQLite, asyncio, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B01](#source-r100-b01), [R100-B03](#source-r100-b03), [R100-B07](#source-r100-b07) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Spotify Library Dashboard | [R096-B01](#source-r096-b01), [R096-B03](#source-r096-b03), [R096-B04](#source-r096-b04), [R096-B05](#source-r096-b05) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B01](#source-r111-b01) |

**Actual length:** 11 bullets; 168 bullet words; 260 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="python-nerdwallet"></a>

## 09. Python · AI Automation Sample (`python-nerdwallet`)

**Origin:** Existing. **Evidence fit:** Existing tailored sample.

**Use for:** Preserved employer-specific sample; re-tailor against a supplied posting.

**Scope / gaps:** The original employer-specific ID is preserved for compatibility. No current NerdWallet posting or employer qualification match was supplied; this is not a new general category.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Python developer building ingestion, local usage analysis, and transcription automation with explicit validation and preserved processing state.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Implemented marketplace listing state transitions with invalid-transition rejection, separating lifecycle rules from Discord command presentation.
- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Merged overlapping session intervals and subtracted recorded waits to avoid double-counting concurrent work.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Automated local Whisper transcription with dated output paths, skipping existing transcripts during repeated runs.
- Added transcript import with paired-audio ordering, content-derived filenames, and dry-run review before copying dated artifacts.
- Validated contact submissions with Zod, returning structured API responses with optional database persistence.

## Skills

Python, SQLite, Django, TypeScript, Node.js, Whisper, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B01](#source-r100-b01), [R100-B03](#source-r100-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B01](#source-r111-b01), [R111-B04](#source-r111-b04) |
| Toronto Zoo Blog | [R127-B08](#source-r127-b08), [R127-B09](#source-r127-b09), [R127-B03](#source-r127-b03) |

**Actual length:** 10 bullets; 147 bullet words; 242 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="it-support"></a>

## 10. IT Support (`it-support`)

**Origin:** Existing. **Evidence fit:** Transferable support fit.

**Use for:** Technical support roles valuing Linux, documentation, and service investigation.

**Scope / gaps:** Uses the PDF-aligned Red Hat engineering role. The separate support-intern title/dates, ticket volumes, CRM tools, and support outcome percentages require confirmation.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Technical candidate combining Linux service investigation, developer onboarding documentation, and customer-facing marketplace operations.

## Experience

### Digital Goods Marketplace | Jul 2025 - Present

Owner-Operator (Customer Support & Sales)

- Managed escrow for digital-goods transactions, with customer support and dispute handling forming part of marketplace operations.
- Ran end-to-end marketplace operations, including pricing, payment risk controls, and coordination of digital-goods fulfillment.
- Implemented middleman verification checks for marketplace transactions to address fraud exposure and chargeback risk.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Documented a Gitea latency incident with dated evidence, remediation guidance, and recovery steps for service operators.
- Added Termux SSH setup, hardening, and diagnostic scripts with a runbook for remote access to self-hosted services.

### Discord Message-Cap Bot | Oct 2026

Python, discord.py, SQLite, asyncio

- Validated channel ownership and administrative permissions before applying server monitoring configuration, rejecting cross-guild channels and missing capabilities.
- Added restart reconciliation for stored message history, restoring tracking state through bounded asynchronous scans after monitoring resumes.

## Skills

Linux, service diagnostics, troubleshooting documentation, Bash, Git, Python, customer communication

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Digital Goods Marketplace | [SRC-MKT-01](#source-src-mkt-01), [SRC-MKT-02](#source-src-mkt-02), [SRC-MKT-04](#source-src-mkt-04) |
| Red Hat | [SRC-RH-05](#source-src-rh-05) |
| Self-Hosted Infrastructure | [R031-B03](#source-r031-b03), [R031-B04](#source-r031-b04), [R031-B05](#source-r031-b05) |
| Discord Message-Cap Bot | [R123-B03](#source-r123-b03), [R123-B05](#source-r123-b05) |

**Actual length:** 9 bullets; 139 bullet words; 229 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="it-support-sql"></a>

## 11. IT Support + SQL (`it-support-sql`)

**Origin:** Existing. **Evidence fit:** Transferable support fit.

**Use for:** Application support roles involving relational data and import troubleshooting.

**Scope / gaps:** The exact existing category name is retained. The evidence establishes ORM and relational data work, not advanced handwritten SQL, production DBA work, or a verified support queue role.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Technical candidate with relational data import workflows, Python diagnostics, Linux service investigation, and developer onboarding documentation.

## Experience

### Digital Goods Marketplace | Jul 2025 - Present

Owner-Operator (Customer Support & Sales)

- Managed escrow for digital-goods transactions, with customer support and dispute handling forming part of marketplace operations.
- Standardized profit-and-loss tracking and payment records, reconciling fulfillment logs with the corresponding financial documentation.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Spotify Library Dashboard | Nov 2018 - Jun 2019

Python, Django, PostgreSQL

- Implemented listening-history CSV upload and server-side import, converting exported play records into database-backed dashboard history.
- Introduced relational history entries linking users, tracks, and play timestamps to retain structured listening events.
- Handled duplicate track keys during ingestion, preserving existing relationships when previously stored library items reappear.

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Documented a Gitea latency incident with dated evidence, remediation guidance, and recovery steps for service operators.

## Skills

Python, Django ORM, PostgreSQL, SQLite, Linux, Bash, data imports, documentation

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Digital Goods Marketplace | [SRC-MKT-01](#source-src-mkt-01), [SRC-MKT-05](#source-src-mkt-05) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Spotify Library Dashboard | [R096-B03](#source-r096-b03), [R096-B05](#source-r096-b05), [R096-B10](#source-r096-b10) |
| Self-Hosted Infrastructure | [R031-B03](#source-r031-b03), [R031-B04](#source-r031-b04) |

**Actual length:** 9 bullets; 135 bullet words; 229 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="it-support-aws"></a>

## 12. IT Support + AWS (`it-support-aws`)

**Origin:** Existing. **Evidence fit:** Review AWS and support scope.

**Use for:** Junior cloud-support roles accepting practice-based AWS exposure.

**Scope / gaps:** Retained AWS practice needs confirmation. No AWS support employment, IAM expertise, production AWS operations, or verified support SLA outcomes are inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Technical candidate combining customer-facing operations, Linux service diagnostics, onboarding documentation, and AWS EC2/Terraform practice.

## Experience

### Digital Goods Marketplace | Jul 2025 - Present

Owner-Operator (Customer Support & Sales)

- Managed escrow for digital-goods transactions, with customer support and dispute handling forming part of marketplace operations.
- Ran end-to-end marketplace operations, including pricing, payment risk controls, and coordination of digital-goods fulfillment.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### AWS Infrastructure Practice | May - Jun 2024

AWS EC2, Terraform, Docker, Kubernetes

- Configured Terraform provisioning for an AWS EC2 t2.micro instance, including instance naming and IP/ID outputs.
- Organized declarative infrastructure configuration into provider settings, variables, and outputs to expose instance details after provisioning.

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Documented a Gitea latency incident with dated evidence, remediation guidance, and recovery steps for service operators.
- Added Termux SSH setup, hardening, and diagnostic scripts with a runbook for remote access to self-hosted services.

## Skills

AWS EC2 and Terraform (practice), Linux, Bash, Kubernetes, Docker, documentation, customer communication

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Digital Goods Marketplace | [SRC-MKT-01](#source-src-mkt-01), [SRC-MKT-02](#source-src-mkt-02) |
| Red Hat | [SRC-RH-02](#source-src-rh-02), [SRC-RH-05](#source-src-rh-05) |
| AWS Infrastructure Practice | [SRC-AWS-01](#source-src-aws-01), [SRC-AWS-02](#source-src-aws-02) |
| Self-Hosted Infrastructure | [R031-B03](#source-r031-b03), [R031-B04](#source-r031-b04), [R031-B05](#source-r031-b05) |

**Actual length:** 9 bullets; 135 bullet words; 230 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="sales"></a>

## 13. Sales (`sales`)

**Origin:** Existing. **Evidence fit:** Transferable sales fit.

**Use for:** Customer-facing digital-goods sales and entry-level sales operations.

**Scope / gaps:** No quota attainment, outbound prospecting volume, CRM proficiency, revenue totals, conversion gains, or vouch counts are claimed. Marketplace entries are retained source summaries.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Customer-facing marketplace operator with experience in pricing, payment records, transaction coordination, and digital-goods fulfillment.

## Experience

### Digital Goods Marketplace | Jul 2025 - Present

Owner-Operator (Customer Support & Sales)

- Managed escrow for digital-goods transactions, with customer support and dispute handling forming part of marketplace operations.
- Ran end-to-end marketplace operations, including pricing, payment risk controls, and coordination of digital-goods fulfillment.
- Used fair-value pricing and product bundles to focus marketplace sales activity on interested buyers.
- Implemented middleman verification checks for marketplace transactions to address fraud exposure and chargeback risk.
- Standardized profit-and-loss tracking and payment records, reconciling fulfillment logs with the corresponding financial documentation.

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Skills

Customer communication, pricing, payment records, transaction coordination, written documentation

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Digital Goods Marketplace | [SRC-MKT-01](#source-src-mkt-01), [SRC-MKT-02](#source-src-mkt-02), [SRC-MKT-03](#source-src-mkt-03), [SRC-MKT-04](#source-src-mkt-04), [SRC-MKT-05](#source-src-mkt-05) |
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B02](#source-r079-b02) |
| Red Hat | [SRC-RH-05](#source-src-rh-05) |

**Actual length:** 8 bullets; 114 bullet words; 198 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="call-centre"></a>

## 14. Call Centre (`call-centre`)

**Origin:** Existing. **Evidence fit:** Transferable service fit.

**Use for:** Entry-level customer service roles with training on phone and queue systems.

**Scope / gaps:** No verified call-centre employment, phone queue volumes, Zendesk, Guru, or Microsoft 365 proficiency is added. This draft presents transferable experience only.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Customer-facing operator with digital transaction coordination, payment recordkeeping, written communication, and technical documentation experience.

## Experience

### Digital Goods Marketplace | Jul 2025 - Present

Owner-Operator (Customer Support & Sales)

- Managed escrow for digital-goods transactions, with customer support and dispute handling forming part of marketplace operations.
- Ran end-to-end marketplace operations, including pricing, payment risk controls, and coordination of digital-goods fulfillment.
- Implemented middleman verification checks for marketplace transactions to address fraud exposure and chargeback risk.
- Standardized profit-and-loss tracking and payment records, reconciling fulfillment logs with the corresponding financial documentation.

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Skills

Customer communication, transaction coordination, payment records, documentation, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Digital Goods Marketplace | [SRC-MKT-01](#source-src-mkt-01), [SRC-MKT-02](#source-src-mkt-02), [SRC-MKT-04](#source-src-mkt-04), [SRC-MKT-05](#source-src-mkt-05) |
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-05](#source-src-rh-05) |

**Actual length:** 7 bullets; 100 bullet words; 183 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="backend-api"></a>

## 15. Backend / API Engineering (`backend-api`)

**Origin:** Proposed. **Evidence fit:** Strong fit.

**Use for:** Junior Python/TypeScript backend and API roles.

**Scope / gaps:** No high-throughput service scale, API latency improvement, distributed architecture, or production incident ownership is inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Backend developer building validated API handlers, explicit state transitions, permission checks, and resumable asynchronous workflows.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Implemented marketplace listing state transitions with invalid-transition rejection, separating lifecycle rules from Discord command presentation.
- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.
- Implemented customer, staff, and developer permission tiers, applying command checks and fallbacks for unconfigured role mappings.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Built a typed Directus content provider, validating CMS posts and media against the application content model.
- Validated contact submissions with Zod, returning structured API responses with optional database persistence.
- Added token-protected cache revalidation with validated payloads, allowing authorized API requests to invalidate selected Next.js cache entries.

### Discord Message-Cap Bot | Oct 2026

Python, discord.py, SQLite, asyncio

- Isolated configuration and cap controllers by Discord guild, preventing monitored channel selections from becoming shared server state.
- Validated channel ownership and administrative permissions before applying server monitoring configuration, rejecting cross-guild channels and missing capabilities.
- Added restart reconciliation for stored message history, restoring tracking state through bounded asynchronous scans after monitoring resumes.

## Skills

Python, TypeScript, Node.js, Next.js API routes, SQLite, Zod, asyncio, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B01](#source-r100-b01), [R100-B03](#source-r100-b03), [R100-B07](#source-r100-b07) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Toronto Zoo Blog | [R127-B01](#source-r127-b01), [R127-B03](#source-r127-b03), [R127-B04](#source-r127-b04) |
| Discord Message-Cap Bot | [R123-B02](#source-r123-b02), [R123-B03](#source-r123-b03), [R123-B05](#source-r123-b05) |

**Actual length:** 11 bullets; 173 bullet words; 270 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="developer-tools"></a>

## 16. Developer Tools / Platform Engineering (`developer-tools`)

**Origin:** Proposed. **Evidence fit:** Strong fit.

**Use for:** Junior CLI, developer productivity, and platform tooling roles.

**Scope / gaps:** Platform here means developer tooling. Organization-wide internal platform adoption, service ownership, and productivity gains are not established.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer building local analysis tools, incremental ingestion, automated document generation, and measurable layout validation workflows.

## Projects

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.
- Added a reconciliation scheduler that preserves unfinished ingestion across bounded scan cycles and notification-driven background updates.

### Portfolio and Resume Pipeline | Feb 2026

Next.js, React, TypeScript, Node.js, headless Chrome

- Automated resume PDF generation with headless Chrome, constructing render URLs and waiting for the local Next.js server.
- Built bounded PDF layout calibration using measured geometry and whitespace targets, with explicit regeneration convergence checks.
- Added content fingerprints and a versioned PDF manifest, skipping unchanged variants while detecting source and styling changes.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Skills

Python, TypeScript, Node.js, SQLite, JSONL, headless Chrome, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B04](#source-r111-b04), [R111-B08](#source-r111-b08) |
| Portfolio and Resume Pipeline | [R085-B02](#source-r085-b02), [R085-B03](#source-r085-b03), [R085-B04](#source-r085-b04) |
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |

**Actual length:** 10 bullets; 155 bullet words; 251 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="automation-data"></a>

## 17. Automation / Data Pipelines (`automation-data`)

**Origin:** Proposed. **Evidence fit:** Strong fit.

**Use for:** Junior automation, ingestion, and data-tooling roles.

**Scope / gaps:** No Airflow, Spark, Kafka pipeline operation, warehouse expertise, or measured business savings are inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer building incremental ingestion, duplicate handling, source validation, and interrupted-run recovery for local data workflows.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.
- Implemented recurring availability windows with IANA timezones and one-time overrides, calculating immutable scheduling snapshots for staff commands.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Codex Session Analytics | Oct 2026

Python, SQLite, JSONL

- Implemented incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming records without reparsing historical logs.
- Built a JSON parser retaining accounting metadata while skipping conversation bodies, avoiding storage of prompts and responses.
- Added a reconciliation scheduler that preserves unfinished ingestion across bounded scan cycles and notification-driven background updates.

### Hourly Forecast Scraper | Oct 2026

Node.js, Chrome DevTools, systemd

- Added publication and local-save sequencing checks so failed publication does not silently replace previously saved forecast artifacts.
- Compared rendered hourly forecasts with structured page data before publication, rejecting disagreements between source representations.
- Recorded pending publication attempts and recovered interrupted-run evidence, leaving explicit failure records when a scraper terminates.

## Skills

Python, JavaScript, Node.js, SQLite, JSONL, systemd, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B03](#source-r100-b03), [R100-B05](#source-r100-b05) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |
| Codex Session Analytics | [R111-B02](#source-r111-b02), [R111-B04](#source-r111-b04), [R111-B08](#source-r111-b08) |
| Hourly Forecast Scraper | [R092-B06](#source-r092-b06), [R092-B09](#source-r092-b09), [R092-B10](#source-r092-b10) |

**Actual length:** 10 bullets; 158 bullet words; 250 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="cloud-native"></a>

## 18. Cloud Native / Kubernetes (`cloud-native`)

**Origin:** Proposed. **Evidence fit:** Reference-led specialty.

**Use for:** Junior cloud-native engineering roles involving Go operators and Helm.

**Scope / gaps:** Kubernetes depth rests on retained employment-source claims, not bank IDs. No production cluster administration, SRE on-call history, certification, or current large-cluster expertise is implied.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer with Kogito operator and Helm contributions, regression-focused configuration fixes, and self-hosted infrastructure tooling.

## Experience

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Implemented Helm deployment templates and configuration for PostgreSQL, Kafka, and Prometheus integration.
- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Defined Nginx virtual hosts for personal sites and hosted services, mapping configured domains to service routes.
- Added Docker Compose configuration and matching Nginx routing for a blog hosted on a VPS.
- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.

### Hourly Forecast Scraper | Oct 2026

Node.js, Chrome DevTools, systemd

- Created systemd service and timer setup for recurring scraping, with tests checking generated execution and scheduling configuration.
- Recorded pending publication attempts and recovered interrupted-run evidence, leaving explicit failure records when a scraper terminates.

## Skills

Kubernetes, Helm, Go, Java, Docker, Nginx, Linux, Bash, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-02](#source-src-rh-02), [SRC-RH-03](#source-src-rh-03), [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Self-Hosted Infrastructure | [R031-B01](#source-r031-b01), [R031-B02](#source-r031-b02), [R031-B03](#source-r031-b03) |
| Hourly Forecast Scraper | [R092-B07](#source-r092-b07), [R092-B10](#source-r092-b10) |

**Actual length:** 10 bullets; 148 bullet words; 228 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="frontend"></a>

## 19. Frontend Engineering (`frontend`)

**Origin:** Proposed. **Evidence fit:** Strong fit.

**Use for:** Junior React/TypeScript interface roles.

**Scope / gaps:** No Lighthouse score, accessibility certification, frame-rate gain, or user retention metric is claimed.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Frontend developer building responsive React interfaces, validated browser state, adaptive layouts, and integrated stream controls.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Built Next.js membership pricing cards linking plan options to configured Discord and Whop signup destinations.
- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Twitch Multistream Workspace | Oct 2026

React, TypeScript, Vite, Twitch embeds

- Validated persisted workspace data before restoration, returning recovery errors for malformed saved JSON and imported backup structures.
- Calculated video-grid layouts from viewport dimensions, fitting stream tiles around the surrounding controls and chat panels.
- Corrected fitted-player visibility after viewport changes, keeping Twitch video surfaces rendered when workspace layouts recalculate.

### Portfolio and Resume Pipeline | Jan - Oct 2026

Next.js, React, TypeScript, Node.js, headless Chrome

- Implemented resume rendering from typed data and reusable React sections, applying document typography and print rules.
- Built an academic-record explorer with typed course data, filter controls, and sortable columns for subject and year views.
- Added content fingerprints and a versioned PDF manifest, skipping unchanged variants while detecting source and styling changes.

## Skills

TypeScript, JavaScript, React, Next.js, Vite, Tailwind CSS, localStorage, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B01](#source-r079-b01), [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-05](#source-src-rh-05) |
| Twitch Multistream Workspace | [R122-B02](#source-r122-b02), [R122-B04](#source-r122-b04), [R122-B10](#source-r122-b10) |
| Portfolio and Resume Pipeline | [R085-B01](#source-r085-b01), [R085-B05](#source-r085-b05), [R085-B04](#source-r085-b04) |

**Actual length:** 10 bullets; 155 bullet words; 254 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="applied-ai"></a>

## 20. Applied AI / LLM Integration (`applied-ai`)

**Origin:** Proposed. **Evidence fit:** Limited applied-AI fit.

**Use for:** Web/automation roles integrating transcription or assisting an AI-focused team.

**Scope / gaps:** The requested umbrella label is retained in the catalog; the resume itself claims transcription integration only. LLM API integration, RAG, model serving, fine-tuning, and evaluations lack approved candidates. Do not use for an LLM-specialist role without more evidence.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer integrating local speech transcription into content workflows and building structured review tools with persisted state.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Toronto Zoo Blog | Mar 2026

Next.js, TypeScript, Directus, Zod, Whisper

- Built a typed Directus content provider, validating CMS posts and media against the application content model.
- Automated local Whisper transcription with dated output paths, skipping existing transcripts during repeated runs.
- Added transcript import with paired-audio ordering, content-derived filenames, and dry-run review before copying dated artifacts.

### OpenClaw Job Operations | Mar 2026

TypeScript, Node.js, SQLite, OpenClaw

- Built fixture-driven ingestion with normalized duplicate keys and SQLite upserts, retaining source and review information for job leads.
- Preserved manual approval and application states when duplicate job evidence arrived, preventing ingestion from resetting review decisions.
- Added resume-variant routing against a local catalog, recording candidate fit and evidence gaps for human review.

## Skills

Whisper, TypeScript, Next.js, Node.js, SQLite, Python, Bash, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |
| Toronto Zoo Blog | [R127-B01](#source-r127-b01), [R127-B08](#source-r127-b08), [R127-B09](#source-r127-b09) |
| OpenClaw Job Operations | [R082-B01](#source-r082-b01), [R082-B03](#source-r082-b03), [R082-B04](#source-r082-b04) |

**Actual length:** 10 bullets; 152 bullet words; 248 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="qa-automation"></a>

## 21. QA / Test Automation (`qa-automation`)

**Origin:** Additional. **Evidence fit:** Adjacent junior fit.

**Use for:** Junior quality engineering roles emphasizing validation and regression fixtures.

**Scope / gaps:** Source references show added checks and test cases; this editing task did not execute them. No professional QA title, coverage percentage, load-testing, or browser E2E suite is inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer with regression fixtures, authorization boundary checks, schema validation, and deterministic behavior checks across web applications.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Java Robotics Lesson | Aug 2026

Next.js, React, TypeScript, Vitest

- Implemented answer checking with normalized aliases and evidence thresholds, returning matched concepts and missing ideas to learners.
- Validated versioned lesson progress from localStorage before restoring saved answers, feedback objects, and timer fields.
- Added regression fixtures for answer validation, persisted progress, and lesson structure alongside the interactive teaching interface.

### Twitch Following Extension | Oct 2026

JavaScript, Twitch Helix, OAuth, Chrome Extensions

- Validated OAuth callback origin, state, and identity scope before accepting extension credentials into authenticated requests.
- Restricted credential-management messages to extension setup pages, keeping arbitrary token fields outside content-script requests.
- Added authorization regression cases for callback mismatches, expired identities, and message-sender restrictions at extension boundaries.

## Skills

TypeScript, JavaScript, Python, Vitest, node:test, regression fixtures, Git, Linux

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Java Robotics Lesson | [R055-B02](#source-r055-b02), [R055-B05](#source-r055-b05), [R055-B10](#source-r055-b10) |
| Twitch Following Extension | [R121-B05](#source-r121-b05), [R121-B06](#source-r121-b06), [R121-B10](#source-r121-b10) |

**Actual length:** 10 bullets; 149 bullet words; 246 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="browser-extensions"></a>

## 22. Browser Extension Development (`browser-extensions`)

**Origin:** Additional. **Evidence fit:** Focused project fit.

**Use for:** Junior JavaScript/browser integration roles or extension contracts.

**Scope / gaps:** Release preparation is supported; Chrome Web Store publication, install counts, ratings, and security certification are not.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

JavaScript developer building Chrome extensions with persisted preferences, OAuth validation, worker-managed credentials, and browser interface integration.

## Projects

### Twitch Following Extension | Oct 2026

JavaScript, Twitch Helix, OAuth, Chrome Extensions

- Collected paginated Twitch streams, validating records and rejecting repeated cursors to prevent malformed pagination from looping.
- Validated OAuth callback origin, state, and identity scope before accepting extension credentials into authenticated requests.
- Restricted credential-management messages to extension setup pages, keeping arbitrary token fields outside content-script requests.
- Persisted Twitch authorization in the extension worker, validating account state and refreshing expired credentials before retrieving streams.

### Remembered-Page Refresh Extension | Oct 2026

JavaScript, Chrome Manifest V3, Python

- Implemented remembered per-page refresh intervals in a Manifest V3 extension, reusing saved timer rules for exact pages.
- Added a toolbar countdown badge showing remaining refresh time while a browser tab timer runs.
- Prepared extension release assets and a Python packaging script that collects files into a submission archive.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Contributed Go and Java changes to Kogito Kubernetes operators, runtimes, deployment tooling, and container images.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Skills

JavaScript, Chrome Extensions, Manifest V3, OAuth, Twitch Helix, Python, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Twitch Following Extension | [R121-B01](#source-r121-b01), [R121-B05](#source-r121-b05), [R121-B06](#source-r121-b06), [R121-B07](#source-r121-b07) |
| Remembered-Page Refresh Extension | [R015-B01](#source-r015-b01), [R015-B02](#source-r015-b02), [R015-B03](#source-r015-b03) |
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-01](#source-src-rh-01), [SRC-RH-05](#source-src-rh-05) |

**Actual length:** 11 bullets; 166 bullet words; 265 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="linux-self-hosting"></a>

## 23. Linux / Self-Hosted Infrastructure (`linux-self-hosting`)

**Origin:** Additional. **Evidence fit:** Focused project fit.

**Use for:** Junior Linux operations, hosting, and automation roles.

**Scope / gaps:** Self-hosting evidence does not establish enterprise fleet administration, production on-call responsibilities, formal security auditing, or SRE service-level ownership.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer configuring self-hosted services, collecting incident evidence, documenting recovery, and scheduling recurring browser-based data workflows.

## Experience

### Fortnite Items Marketplace | Jan 2026 - Feb 2026

Freelance Python Engineer | Python, discord.py, asyncio

- Added asynchronous listing expiry with bounded concurrent processing, refreshing market boards when scheduled listings become unavailable.
- Implemented customer, staff, and developer permission tiers, applying command checks and fallbacks for unconfigured role mappings.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Defined Nginx virtual hosts for personal sites and hosted services, mapping configured domains to service routes.
- Added Docker Compose configuration and matching Nginx routing for a blog hosted on a VPS.
- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Added Termux SSH setup, hardening, and diagnostic scripts with a runbook for remote access to self-hosted services.

### Hourly Forecast Scraper | Oct 2026

Node.js, Chrome DevTools, systemd

- Created systemd service and timer setup for recurring scraping, with tests checking generated execution and scheduling configuration.
- Recorded pending publication attempts and recovered interrupted-run evidence, leaving explicit failure records when a scraper terminates.

## Skills

Linux, Bash, Nginx, Docker Compose, systemd, SSH, Python, Node.js, Git

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| Fortnite Items Marketplace | [R100-B03](#source-r100-b03), [R100-B07](#source-r100-b07) |
| Red Hat | [SRC-RH-02](#source-src-rh-02), [SRC-RH-05](#source-src-rh-05) |
| Self-Hosted Infrastructure | [R031-B01](#source-r031-b01), [R031-B02](#source-r031-b02), [R031-B03](#source-r031-b03), [R031-B05](#source-r031-b05) |
| Hourly Forecast Scraper | [R092-B07](#source-r092-b07), [R092-B10](#source-r092-b10) |

**Actual length:** 10 bullets; 154 bullet words; 249 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="support-automation"></a>

## 24. Support Automation Engineering (`support-automation`)

**Origin:** Additional. **Evidence fit:** Adjacent junior fit.

**Use for:** Technical support tooling and workflow automation roles.

**Scope / gaps:** Discord ticket creation is the demonstrated ticket workflow. Zendesk/Guru integration, support SLA improvements, and call-centre systems are not established.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer building ticket-creation workflows, permission checks, operational diagnostics, and reusable onboarding documentation.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Implemented responsive header navigation with a mobile-menu toggle and scroll-aware presentation across screen sizes.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests for the corrected behavior.
- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Discord Marketplace Workflows | Jan 2026

Python, discord.py, asyncio

- Connected purchase commands to Discord ticket creation, carrying selected listing details into dedicated buyer conversations.
- Implemented customer, staff, and developer permission tiers, applying command checks and fallbacks for unconfigured role mappings.
- Added fee-proof confirmation notifications that route buyer payment evidence to configured users and operations staff for manual review.

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Documented a Gitea latency incident with dated evidence, remediation guidance, and recovery steps for service operators.
- Added Termux SSH setup, hardening, and diagnostic scripts with a runbook for remote access to self-hosted services.

## Skills

Python, TypeScript, asyncio, Linux, Bash, Git, diagnostic scripts, documentation

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B03](#source-r079-b03) |
| Red Hat | [SRC-RH-04](#source-src-rh-04), [SRC-RH-05](#source-src-rh-05) |
| Discord Marketplace Workflows | [R100-B04](#source-r100-b04), [R100-B07](#source-r100-b07), [R100-B10](#source-r100-b10) |
| Self-Hosted Infrastructure | [R031-B03](#source-r031-b03), [R031-B04](#source-r031-b04), [R031-B05](#source-r031-b05) |

**Actual length:** 10 bullets; 154 bullet words; 244 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

<a id="technical-documentation"></a>

## 25. Developer Documentation / Technical Writing (`technical-documentation`)

**Origin:** Additional. **Evidence fit:** Adjacent junior fit.

**Use for:** Junior developer documentation and technical enablement roles.

**Scope / gaps:** Good adjacent material for junior developer-facing writing. No professional technical-writer employment, documentation readership metrics, editorial leadership, or complete API documentation portfolio is inferred.

### Copyable resume

```markdown
# Kevin Mok

647-685-2500 | <EMAIL>  
linkedin.com/in/Kev-Mok | github.com/Kevin-Mok

Developer producing onboarding guides, operational runbooks, incident records, and automated documentation from structured engineering sources.

## Experience

### www.ntcharts.com | Jan 2026 - Feb 2026

Freelance Frontend Developer | TypeScript, React, Next.js, Tailwind CSS

- Centralized navigation, membership tiers, and legal links in typed configuration shared across React components.
- Generated branded Open Graph images with Next.js ImageResponse and local logo assets for website sharing previews.

### Red Hat | May 2020 - Aug 2021

Cloud/Software Engineer Intern | Kubernetes, Go, Java

- Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

## Projects

### Self-Hosted Infrastructure | Mar 2026

Linux, Bash, Nginx, Docker Compose

- Added shell scripts that capture Gitea service status and preserve incident evidence for operational investigation.
- Documented a Gitea latency incident with dated evidence, remediation guidance, and recovery steps for service operators.
- Added Termux SSH setup, hardening, and diagnostic scripts with a runbook for remote access to self-hosted services.

### Programming Practice Documentation | Apr 2026

Python, GraphQL, Markdown

- Automated problem documentation from solution files and LeetCode metadata, grouping exercises and identifying available local harnesses.
- Added a GraphQL catalog downloader that normalizes problem identifiers and metadata into sorted JSON for local tooling.

## Skills

Markdown, Git, Linux, Python, Bash, TypeScript, onboarding documentation, operational runbooks

## Education

**University of Toronto (St. George) | 2019 - 2024**  
Computer Science Specialist | 3.84 GPA (CS). Graduated with High Distinction.
```

### Selected source map

| Resume entry, in reading order | Bullet sources, in displayed order |
|---|---|
| www.ntcharts.com | [R079-B02](#source-r079-b02), [R079-B05](#source-r079-b05) |
| Red Hat | [SRC-RH-05](#source-src-rh-05) |
| Self-Hosted Infrastructure | [R031-B03](#source-r031-b03), [R031-B04](#source-r031-b04), [R031-B05](#source-r031-b05) |
| Programming Practice Documentation | [R049-B09](#source-r049-b09), [R049-B10](#source-r049-b10) |

**Actual length:** 8 bullets; 124 bullet words; 218 total resume words. No candidate combinations.

[Back to variant index](#variant-index)

---

## Source registry

This registry sits outside the copyable resume blocks. Approved IDs retain their original repository, candidate wording, evidence dates, and commit links. Local `SRC-*` IDs identify retained reference statements; they do not upgrade those statements into independently bank-approved evidence.

<a id="source-r015-b01"></a>

### R015-B01

**Repository:** R015 - Kevin-Mok/auto-refresh-extension

Purpose: Remembered-page refresh Chrome extension. Contribution dates: 2026-10-21 to 2026-10-21. Technologies: JavaScript, Chrome Manifest V3. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented per-page remembered refresh intervals in a Manifest V3 Chrome extension, allowing exact pages to reuse saved timer rules.

- Category: Developer Tools / Platform Engineering. Secondary: Frontend Engineering. Words: 19.
  - Evidence: Kevin Mok, 2026-10-21, [563a4c0989d0:src/background.js](https://github.com/Kevin-Mok/auto-refresh-extension/blob/563a4c0989d00ddc23a90beefa814836e3995d39/src/background.js).

<a id="source-r015-b02"></a>

### R015-B02

**Repository:** R015 - Kevin-Mok/auto-refresh-extension

Purpose: Remembered-page refresh Chrome extension. Contribution dates: 2026-10-21 to 2026-10-21. Technologies: JavaScript, Chrome Manifest V3. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added a toolbar countdown on the extension action badge so users can see the remaining refresh time while a tab timer runs.

- Category: Frontend Engineering. Secondary: Developer Tools / Platform Engineering. Words: 22.
  - Evidence: Kevin Mok, 2026-10-21, [e74a1f64c9b8:src/background.js](https://github.com/Kevin-Mok/auto-refresh-extension/blob/e74a1f64c9b86a3b3870bea91e5f1ff6361814d5/src/background.js).

<a id="source-r015-b03"></a>

### R015-B03

**Repository:** R015 - Kevin-Mok/auto-refresh-extension

Purpose: Remembered-page refresh Chrome extension. Contribution dates: 2026-10-21 to 2026-10-21. Technologies: JavaScript, Chrome Manifest V3. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Prepared Chrome Web Store release assets and a Python packaging script that collects extension files into a submission archive.

- Category: Developer Tools / Platform Engineering. Secondary: Frontend Engineering. Words: 19.
  - Evidence: Kevin Mok, 2026-10-21, [18c09f1fe2f5:scripts/release.py](https://github.com/Kevin-Mok/auto-refresh-extension/blob/18c09f1fe2f5e2638c0d68dd76a55fbb23762c9c/scripts/release.py).

<a id="source-r031-b01"></a>

### R031-B01

**Repository:** R031 - Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Defined Nginx virtual-host configs for personal sites and hosted services, mapping configured domains to their respective service routes.

- Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-13, [bc82d420d522:configs/nginx/kevin-mok.com.conf](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/nginx/kevin-mok.com.conf).

<a id="source-r031-b02"></a>

### R031-B02

**Repository:** R031 - Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added Docker Compose configuration for the Toronto Zoo blog and matching Nginx host routing for the VPS service.

- Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-13, [bc82d420d522:configs/docker/zoo-blog/docker-compose.yml](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/docker/zoo-blog/docker-compose.yml); Kevin Mok, 2026-03-13, [bc82d420d522:configs/nginx/torontozooreport.com.conf](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/nginx/torontozooreport.com.conf).

<a id="source-r031-b03"></a>

### R031-B03

**Repository:** R031 - Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added Gitea state-audit and incident-capture shell scripts to collect service status and preserve evidence during operational investigations and response.

- Category: Developer Tools / Platform Engineering. Secondary: Automation / Data Pipelines. Words: 19.
  - Evidence: Kevin Mok, 2026-03-18, [04ae5d4dfd3d:scripts/audit-gitea-state.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/04ae5d4dfd3db134d6863be3bebba35cc9245d41/scripts/audit-gitea-state.sh); Kevin Mok, 2026-03-18, [04ae5d4dfd3d:scripts/capture-gitea-incident.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/04ae5d4dfd3db134d6863be3bebba35cc9245d41/scripts/capture-gitea-incident.sh).

<a id="source-r031-b04"></a>

### R031-B04

**Repository:** R031 - Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Documented a Gitea spam-induced latency incident with dated evidence, remediation guidance, and recovery steps for service operators maintaining the Git host.

- Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-03-18, [af14fa51c19b:docs/incidents/2026-03-18-gitea-spam-induced-latency.md](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/af14fa51c19b4eed81b0e41c9ebe50bfc80736ed/docs/incidents/2026-03-18-gitea-spam-induced-latency.md).

<a id="source-r031-b05"></a>

### R031-B05

**Repository:** R031 - Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added Android Termux SSH setup, hardening, and diagnostic scripts with a runbook for phone-to-home remote access to the self-hosted services.

- Category: Developer Tools / Platform Engineering. Secondary: Automation / Data Pipelines. Words: 20.
  - Evidence: Kevin Mok, 2026-03-19, [9ba907aa71c7:scripts/setup-phone-ssh.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/9ba907aa71c72ed65fd9a8441cd9fae7af3a8a39/scripts/setup-phone-ssh.sh).

<a id="source-r049-b09"></a>

### R049-B09

**Repository:** R049 - Kevin-Mok/leetcode

Purpose: Algorithm practice with Python solutions, local harnesses and documentation automation.. Contribution dates: 2022-05-13T16:21:03-04:00 to 2026-04-22T17:17:08-04:00. Technologies: Python, unittest, heapq, deque, GraphQL. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Automated problem documentation from tracked solution files and LeetCode metadata, grouping exercises by category and identifying available local harnesses and tests.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-04-07, [04a9ee0c188f:scripts/update_readme.py](https://github.com/Kevin-Mok/leetcode/blob/04a9ee0c188ff3ff06cbd35be9f20e7585b14a10/scripts/update_readme.py).

<a id="source-r049-b10"></a>

### R049-B10

**Repository:** R049 - Kevin-Mok/leetcode

Purpose: Algorithm practice with Python solutions, local harnesses and documentation automation.. Contribution dates: 2022-05-13T16:21:03-04:00 to 2026-04-22T17:17:08-04:00. Technologies: Python, unittest, heapq, deque, GraphQL. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added a GraphQL catalog downloader that normalizes problem identifiers and metadata into sorted JSON, providing a local reference for practice tooling.

- Category: Automation / Data Pipelines. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-04-01, [f15e94a8fa43:scripts/download_problem_catalog.py](https://github.com/Kevin-Mok/leetcode/blob/f15e94a8fa43acbf9c55596091fdfb05fefc0e34/scripts/download_problem_catalog.py).

<a id="source-r055-b02"></a>

### R055-B02

**Repository:** R055 - Kevin-Mok/java-lesson-4

Purpose: Java robot modes lesson with structured feedback, persistent progress and teacher guidance.. Contribution dates: 2026-08-19T09:55:07-04:00 to 2026-08-19T12:08:10-04:00. Technologies: Next.js, React, TypeScript, Java, Vitest, localStorage. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented concept-answer checking with normalized aliases and minimum evidence thresholds, returning both matched concepts and missing ideas for focused learner feedback.

- Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/answer-check.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/answer-check.ts).

<a id="source-r055-b05"></a>

### R055-B05

**Repository:** R055 - Kevin-Mok/java-lesson-4

Purpose: Java robot modes lesson with structured feedback, persistent progress and teacher guidance.. Contribution dates: 2026-08-19T09:55:07-04:00 to 2026-08-19T12:08:10-04:00. Technologies: Next.js, React, TypeScript, Java, Vitest, localStorage. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Sanitized versioned lesson progress loaded from localStorage, validating answer records, feedback objects and timer fields before restoring learner interaction state locally.

- Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/storage.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/storage.ts).

<a id="source-r055-b10"></a>

### R055-B10

**Repository:** R055 - Kevin-Mok/java-lesson-4

Purpose: Java robot modes lesson with structured feedback, persistent progress and teacher guidance.. Contribution dates: 2026-08-19T09:55:07-04:00 to 2026-08-19T12:08:10-04:00. Technologies: Next.js, React, TypeScript, Java, Vitest, localStorage. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added regression fixtures for answer validation, persisted progress and lesson structure, defining expected feedback behavior alongside the interactive robotics teaching interface.

- Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:tests/answer-check.test.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/tests/answer-check.test.ts).

<a id="source-r079-b01"></a>

### R079-B01

**Repository:** R079 - Kevin-Mok/nomar-trading-club-membership-site

Purpose: Next.js landing page for a trading-education community with external membership links.. Contribution dates: 2026-01-23T10:42:02-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Next.js, React, TypeScript, Tailwind CSS, IntersectionObserver. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented data-driven membership pricing cards with tier-specific Discord and Whop destinations, routing visitors from the landing page to the configured external signup links.

- Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:components/Pricing.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/components/Pricing.tsx); Kevin Mok, 2026-01-25, [12599b023ada:components/Pricing.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/12599b023ada1aa183e64fd2b9a05069ba1d7d5f/components/Pricing.tsx).

<a id="source-r079-b02"></a>

### R079-B02

**Repository:** R079 - Kevin-Mok/nomar-trading-club-membership-site

Purpose: Next.js landing page for a trading-education community with external membership links.. Contribution dates: 2026-01-23T10:42:02-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Next.js, React, TypeScript, Tailwind CSS, IntersectionObserver. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Centralized community navigation, membership tiers and legal-page links in typed site configuration, keeping repeated landing-page content consistent across the corresponding React components.

- Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-25, [77a4e576c8bc:lib/site.ts](https://github.com/Kevin-Mok/nomar-stocks/blob/77a4e576c8bc2c88619439674387c7b058f25fd8/lib/site.ts).

<a id="source-r079-b03"></a>

### R079-B03

**Repository:** R079 - Kevin-Mok/nomar-trading-club-membership-site

Purpose: Next.js landing page for a trading-education community with external membership links.. Contribution dates: 2026-01-23T10:42:02-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Next.js, React, TypeScript, Tailwind CSS, IntersectionObserver. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built responsive header navigation with a React mobile-menu toggle and scroll-aware presentation, preserving access to pricing and section links across screen sizes.

- Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:components/Header.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/components/Header.tsx).

<a id="source-r079-b05"></a>

### R079-B05

**Repository:** R079 - Kevin-Mok/nomar-trading-club-membership-site

Purpose: Next.js landing page for a trading-education community with external membership links.. Contribution dates: 2026-01-23T10:42:02-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Next.js, React, TypeScript, Tailwind CSS, IntersectionObserver. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Generated branded Open Graph images with Next.js ImageResponse and local logo assets, supplying image metadata for social sharing previews of the community website.

- Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-01-23, [d447b22aace1:app/opengraph-image.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/d447b22aace1908d68dc23c5c057b0d967d23f1c/app/opengraph-image.tsx).

<a id="source-r082-b01"></a>

### R082-B01

**Repository:** R082 - Kevin-Mok/openclaw

Purpose: Local job-operations proof of concept with fixture ingestion and browser-backed news/job synchronization.. Contribution dates: 2026-03-12T16:14:57-04:00 to 2026-03-13T15:54:24-04:00. Technologies: TypeScript, Node.js, SQLite, Vitest, OpenClaw browser adapter, pass. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built fixture-driven job ingestion with normalized duplicate keys and SQLite upserts, merging repeated leads while retaining source and review information for local triage workflows.

- Category: Automation / Data Pipelines. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/pipeline.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/pipeline.ts).

<a id="source-r082-b03"></a>

### R082-B03

**Repository:** R082 - Kevin-Mok/openclaw

Purpose: Local job-operations proof of concept with fixture ingestion and browser-backed news/job synchronization.. Contribution dates: 2026-03-12T16:14:57-04:00 to 2026-03-13T15:54:24-04:00. Technologies: TypeScript, Node.js, SQLite, Vitest, OpenClaw browser adapter, pass. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Preserved manual approval and application states when duplicate job evidence arrived, preventing later ingestion from resetting completed human review decisions in the local pipeline.

- Category: Automation / Data Pipelines. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/policy.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/policy.ts).

<a id="source-r082-b04"></a>

### R082-B04

**Repository:** R082 - Kevin-Mok/openclaw

Purpose: Local job-operations proof of concept with fixture ingestion and browser-backed news/job synchronization.. Contribution dates: 2026-03-12T16:14:57-04:00 to 2026-03-13T15:54:24-04:00. Technologies: TypeScript, Node.js, SQLite, Vitest, OpenClaw browser adapter, pass. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added résumé-variant routing against a local catalog, recording candidate fit and evidence gaps instead of treating a suggested résumé match as verified qualification.

- Category: Developer Tools / Platform Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/routing.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/routing.ts).

<a id="source-r085-b01"></a>

### R085-B01

**Repository:** R085 - Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented résumé rendering from typed data and reusable React sections, applying document-style typography and print rules while retaining an interactive portfolio presentation.

- Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-11, [48a5803ffb46:components/tiles/content/ResumeContent.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/48a5803ffb46f3bc707fdfa4ca9fb6eeff79e32a/components/tiles/content/ResumeContent.tsx).

<a id="source-r085-b02"></a>

### R085-B02

**Repository:** R085 - Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Automated variant-specific résumé PDF generation with headless Chrome, constructing render URLs and waiting for the local Next.js server before printing each configured document.

- Category: Developer Tools / Platform Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-02-18, [105d409be68e:scripts/generate-resume-pdfs.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/105d409be68e364ae3a4125fbbac8fde6d112bb0/scripts/generate-resume-pdfs.mjs).

<a id="source-r085-b03"></a>

### R085-B03

**Repository:** R085 - Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built iterative PDF layout calibration using measured geometry and baseline whitespace targets, adjusting per-variant print variables through bounded regeneration cycles with explicit convergence checks.

- Category: Developer Tools / Platform Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-02-20, [c2167e7c6853:scripts/calibrate-resume-layout.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/c2167e7c68538e71b41b1d62bad5ef712c7cf55a/scripts/calibrate-resume-layout.mjs).

<a id="source-r085-b04"></a>

### R085-B04

**Repository:** R085 - Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added content fingerprints and a versioned PDF manifest to select regeneration work, skipping unchanged résumé variants while detecting relevant source and styling changes locally.

- Category: Developer Tools / Platform Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-02-21, [caeb63e0396d:scripts/generate-resume-pdfs.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/caeb63e0396d75041afb970822711c0593cc2b1a/scripts/generate-resume-pdfs.mjs).

<a id="source-r085-b05"></a>

### R085-B05

**Repository:** R085 - Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built an academic-record explorer with typed course data, filter controls and sortable columns, allowing subject, year and verified-language views without changing the underlying records.

- Category: Frontend Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-10-29, [c9266ee1624b:components/academics/AcademicExplorer.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/c9266ee1624bf6b6b5a98f37d8238c66bd3b2f41/components/academics/AcademicExplorer.tsx).

<a id="source-r092-b06"></a>

### R092-B06

**Repository:** R092 - Kevin-Mok/scrape-weather-network

Purpose: Weather Network hourly forecast scraper and publisher. Contribution dates: 2026-10-20T16:41:08-04:00 to 2026-10-29T18:43:13-04:00. Technologies: Node.js, JavaScript, Chrome DevTools, systemd, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added validated publication and local-save sequencing, testing failure cases so unsuccessful publication does not silently replace previously saved forecast artifacts.

- Category: Automation / Data Pipelines. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-10-20, [39a3c4cc3391:test/publication.test.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/39a3c4cc3391e99d958d382e2e1cecc056c568b2/test/publication.test.mjs).

<a id="source-r092-b07"></a>

### R092-B07

**Repository:** R092 - Kevin-Mok/scrape-weather-network

Purpose: Weather Network hourly forecast scraper and publisher. Contribution dates: 2026-10-20T16:41:08-04:00 to 2026-10-29T18:43:13-04:00. Technologies: Node.js, JavaScript, Chrome DevTools, systemd, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Created systemd service and timer setup for recurring scraping, with setup tests checking the generated execution configuration and scheduling workflow.

- Category: Automation / Data Pipelines. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-10-20, [39a3c4cc3391:test/setup.test.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/39a3c4cc3391e99d958d382e2e1cecc056c568b2/test/setup.test.mjs).

<a id="source-r092-b09"></a>

### R092-B09

**Repository:** R092 - Kevin-Mok/scrape-weather-network

Purpose: Weather Network hourly forecast scraper and publisher. Contribution dates: 2026-10-20T16:41:08-04:00 to 2026-10-29T18:43:13-04:00. Technologies: Node.js, JavaScript, Chrome DevTools, systemd, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Compared rendered hourly forecasts with structured page data before publication, rejecting disagreement so scraped output cannot silently combine conflicting source representations.

- Category: Automation / Data Pipelines. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-29, [b01622ead99b:src/browser.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/b01622ead99b2ee1a4c5da3912cfcbe7e644c90d/src/browser.mjs).

<a id="source-r092-b10"></a>

### R092-B10

**Repository:** R092 - Kevin-Mok/scrape-weather-network

Purpose: Weather Network hourly forecast scraper and publisher. Contribution dates: 2026-10-20T16:41:08-04:00 to 2026-10-29T18:43:13-04:00. Technologies: Node.js, JavaScript, Chrome DevTools, systemd, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Recorded pending publication attempts and recovered interrupted-run evidence, writing explicit failure records so a terminated scraper does not leave an unexplained publication state.

- Category: Automation / Data Pipelines. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-29, [b01622ead99b:src/publication-attempt.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/b01622ead99b2ee1a4c5da3912cfcbe7e644c90d/src/publication-attempt.mjs).

<a id="source-r096-b01"></a>

### R096-B01

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Separated the Django application into login, API and graph modules, preserving library scanning and authentication through dedicated application URLs and views.

- Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-06-29, [c949ecd3cc07:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/c949ecd3cc07355a2b3a2a6b575f57560d0ad020/api/views.py).

<a id="source-r096-b03"></a>

### R096-B03

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented listening-history CSV upload handling and server-side import, converting exported play records into database-backed history for the authenticated dashboard workflow.

- Category: Python + Django. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2018-11-07, [920a9ad7724c:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/920a9ad7724c1c3348a56757c6d4ab2030a14add/api/views.py).

<a id="source-r096-b04"></a>

### R096-B04

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added incremental listening-history ingestion after the latest stored event, avoiding repeated insertion of older history rows when processing subsequent exported files.

- Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-11-04, [a399960a4913:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/a399960a49136f48d82d01e846199d297545144d/api/views.py).

<a id="source-r096-b05"></a>

### R096-B05

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Introduced relational history entries connecting users, tracks and play timestamps, allowing the dashboard to retain a structured record of individual listening events.

- Category: Python + Django. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2018-11-04, [d06e5912cca0:api/models.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/d06e5912cca0c99970552c595c800baa32c647ff/api/models.py).

<a id="source-r096-b06"></a>

### R096-B06

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added a Django management command for history ingestion, allowing the existing importer to process listening records through a repeatable administrative entry point.

- Category: Python + Django. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2018-11-17, [4ddf11aa41cb:api/management/commands/update-history.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/4ddf11aa41cb0bde3f5409de62f9693199b65d99/api/management/commands/update-history.py).

<a id="source-r096-b10"></a>

### R096-B10

**Repository:** R096 - Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Handled duplicate track keys during library ingestion, preserving the existing track relationship rather than failing when a previously stored item reappears.

- Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2019-06-07, [89432834f630:api/utils.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/89432834f63074b15a5fd0bc324bc0fc5c36f496/api/utils.py).

<a id="source-r100-b01"></a>

### R100-B01

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented explicit marketplace listing state transitions with invalid-transition rejection, keeping listing lifecycle rules separate from Discord command and interaction presentation code.

- Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-03, [f279d528ddb2:cogs/stbmarket/state_machine.py](https://github.com/Kevin-Mok/stb-mkt/blob/f279d528ddb2c55abe6129b4db50484b2e0d3caf/cogs/stbmarket/state_machine.py).

<a id="source-r100-b03"></a>

### R100-B03

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added asynchronous listing expiry cycles with bounded concurrent processing, transitioning eligible listings and refreshing market boards when scheduled listings become unavailable.

- Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-05, [41c5595af718:cogs/stbmarket/tasks/listing_expiry.py](https://github.com/Kevin-Mok/stb-mkt/blob/41c5595af718b7ca70d8656305808e72ec6c7f90/cogs/stbmarket/tasks/listing_expiry.py).

<a id="source-r100-b04"></a>

### R100-B04

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Connected purchase commands to Discord ticket creation, carrying selected listing details into a dedicated buyer conversation rather than requiring manual ticket setup.

- Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-04, [11a0c40c78c1:cogs/stbmarket/commands/purchase.py](https://github.com/Kevin-Mok/stb-mkt/blob/11a0c40c78c112403322fa85db8be8bc773448e8/cogs/stbmarket/commands/purchase.py).

<a id="source-r100-b05"></a>

### R100-B05

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented recurring market availability windows with IANA timezones and one-time overrides, calculating immutable availability snapshots for staff-facing scheduling and status commands.

- Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-07, [8e100789b49e:cogs/stbmarket/services/availability.py](https://github.com/Kevin-Mok/stb-mkt/blob/8e100789b49e02e22e49257e37d9e4bc66a64528/cogs/stbmarket/services/availability.py).

<a id="source-r100-b07"></a>

### R100-B07

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented configurable customer, staff and developer permission tiers, applying command checks and explicit fallbacks when server role mappings have not been configured.

- Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-08, [9b7bb4f493fe:cogs/stbmarket/permissions.py](https://github.com/Kevin-Mok/stb-mkt/blob/9b7bb4f493fe1b609c79d1c5253097ebe82472ff/cogs/stbmarket/permissions.py).

<a id="source-r100-b10"></a>

### R100-B10

**Repository:** R100 - Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added fee-proof confirmation notifications for the buyer workflow, routing required payment evidence to the configured user and operations staff for manual review.

- Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-08, [6524ee580f7c:cogs/stbmarket/tasks/proof_listener.py](https://github.com/Kevin-Mok/stb-mkt/blob/6524ee580f7c778288c5238817b94d3bffb0bab0/cogs/stbmarket/tasks/proof_listener.py).

<a id="source-r111-b01"></a>

### R111-B01

**Repository:** R111 - Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Implemented interval-based work accounting that merges overlapping session spans and subtracts recorded waits, avoiding double-counted elapsed time when concurrent sessions overlap.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-06, [181ea1729b16:src/codex_time/accounting.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/181ea1729b1658ef966dd722fcf95c71920ab991/src/codex_time/accounting.py).

<a id="source-r111-b02"></a>

### R111-B02

**Repository:** R111 - Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming appended session records without reparsing every historical rollout during each scan.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/ingest.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/ingest.py).

<a id="source-r111-b04"></a>

### R111-B04

**Repository:** R111 - Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built a content-selecting JSON parser that retains accounting metadata while skipping conversation bodies, allowing usage ingestion without storing full prompt and response text.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/ingest.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/ingest.py).

<a id="source-r111-b06"></a>

### R111-B06

**Repository:** R111 - Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added token usage reports grouped by model, session and directory, separating observed token totals from estimated API-equivalent costs in the resulting summaries.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [625e8247130f:src/codex_time/token_reporting.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/625e8247130f859d3ff7da25549845f9cc06db62/src/codex_time/token_reporting.py).

<a id="source-r111-b08"></a>

### R111-B08

**Repository:** R111 - Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added a reconciliation scheduler for changed and pending session files, preserving unfinished ingestion work across bounded scan cycles and notification-driven background updates.

- Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/reconciliation.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/reconciliation.py).

<a id="source-r121-b01"></a>

### R121-B01

**Repository:** R121 - Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Collected followed live streams through paginated Twitch responses, validating records and rejecting repeated cursors so category filtering does not loop on malformed pagination.

- Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-20, [dfcdadc02a37:src/core.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/dfcdadc02a37de9d8f1294af663c0c1e2e4ed385/src/core.js).

<a id="source-r121-b05"></a>

### R121-B05

**Repository:** R121 - Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Validated OAuth callback origin, state and identity scope, rejecting mismatched authorization responses before accepting extension credentials into the authenticated request workflow.

- Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:src/auth.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/src/auth.js).

<a id="source-r121-b06"></a>

### R121-B06

**Repository:** R121 - Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Restricted credential-management messages to extension setup pages, allowing content scripts to request snapshots without receiving or supplying arbitrary authorization token fields.

- Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:src/auth.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/src/auth.js).

<a id="source-r121-b07"></a>

### R121-B07

**Repository:** R121 - Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Persisted and renewed Twitch authorization in the extension worker, validating saved account state and refreshing expired credentials before retrieving followed stream data.

- Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-25, [e8fc929d4509:src/background.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/e8fc929d450974f0d765abee81f2cce34c462767/src/background.js).

<a id="source-r121-b10"></a>

### R121-B10

**Repository:** R121 - Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added authorization regression cases for callback mismatches, expired identities and message-sender restrictions, documenting the extension boundary between setup pages and injected content scripts.

- Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:tests/auth.test.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/tests/auth.test.js).

<a id="source-r122-b02"></a>

### R122-B02

**Repository:** R122 - Kevin-Mok/twitch-grid

Purpose: Twitch multistream browser workspace. Contribution dates: 2026-10-22T14:44:34-04:00 to 2026-10-23T17:44:22-04:00. Technologies: React, TypeScript, Vite, Twitch embeds, Vitest, Playwright. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Validated persisted workspace data before loading localStorage, returning actionable recovery errors when saved JSON or imported backup structure fails the expected schema.

- Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [6ca26a63f90f:src/storage.ts](https://github.com/Kevin-Mok/twitch-grid/blob/6ca26a63f90fc03ca27b107bb50d6a28dfac79a8/src/storage.ts).

<a id="source-r122-b04"></a>

### R122-B04

**Repository:** R122 - Kevin-Mok/twitch-grid

Purpose: Twitch multistream browser workspace. Contribution dates: 2026-10-22T14:44:34-04:00 to 2026-10-23T17:44:22-04:00. Technologies: React, TypeScript, Vite, Twitch embeds, Vitest, Playwright. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Calculated video-grid layouts from available viewport dimensions, fitting stream tiles within the workspace while accounting for the surrounding control and chat panels.

- Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [a43169a58058:src/components/PlayerSurface.tsx](https://github.com/Kevin-Mok/twitch-grid/blob/a43169a580581abc0b0ab2ce198469a7203faa2f/src/components/PlayerSurface.tsx).

<a id="source-r122-b10"></a>

### R122-B10

**Repository:** R122 - Kevin-Mok/twitch-grid

Purpose: Twitch multistream browser workspace. Contribution dates: 2026-10-22T14:44:34-04:00 to 2026-10-23T17:44:22-04:00. Technologies: React, TypeScript, Vite, Twitch embeds, Vitest, Playwright. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Corrected fitted player visibility after viewport layout changes, keeping Twitch video surfaces rendered when the workspace resizes or recalculates stream placement.

- Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-23, [de6ce959ff43:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/de6ce959ff43a7d76ccedfeb6e85929e4af679ca/src/player/manager.ts).

<a id="source-r123-b02"></a>

### R123-B02

**Repository:** R123 - Kevin-Mok/msg-cap-discord-bot

Purpose: Discord per-guild message-cap and tweet-reader bot. Contribution dates: 2026-10-02T14:01:32-04:00 to 2026-10-22T19:04:19-04:00. Technologies: Python, discord.py, SQLite, asyncio, unittest. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Isolated channel configuration and cap controllers by Discord guild, preventing one server's monitored channel selection from becoming shared state for other servers.

- Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-02, [339316ade823:guild_bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/339316ade823959096c6af4ef2d67b502ed4f3a9/guild_bot.py).

<a id="source-r123-b03"></a>

### R123-B03

**Repository:** R123 - Kevin-Mok/msg-cap-discord-bot

Purpose: Discord per-guild message-cap and tweet-reader bot. Contribution dates: 2026-10-02T14:01:32-04:00 to 2026-10-22T19:04:19-04:00. Technologies: Python, discord.py, SQLite, asyncio, unittest. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Validated channel ownership and administrative permissions during server setup, rejecting cross-guild channels or missing bot capabilities before applying a new monitoring configuration.

- Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-02, [339316ade823:guild_bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/339316ade823959096c6af4ef2d67b502ed4f3a9/guild_bot.py).

<a id="source-r123-b05"></a>

### R123-B05

**Repository:** R123 - Kevin-Mok/msg-cap-discord-bot

Purpose: Discord per-guild message-cap and tweet-reader bot. Contribution dates: 2026-10-02T14:01:32-04:00 to 2026-10-22T19:04:19-04:00. Technologies: Python, discord.py, SQLite, asyncio, unittest. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added restart reconciliation for stored message history, restoring tracking state through bounded asynchronous history scans after the bot process resumes monitoring.

- Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-03, [be01d454e4e4:restart_recovery.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/be01d454e4e42bc2975392527bb332d13ca231f9/restart_recovery.py).

<a id="source-r127-b01"></a>

### R127-B01

**Repository:** R127 - Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Built a typed Directus content provider with validated post mapping, translating CMS media and animal sections into the blog's application-level content model.

- Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [cfbd623cdfcb:lib/directus/queries.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/cfbd623cdfcbca0b84896a437ef95aaf9a2ff8ef/lib/directus/queries.ts).

<a id="source-r127-b03"></a>

### R127-B03

**Repository:** R127 - Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Validated contact submissions with Zod and optional database persistence, returning structured API responses while keeping contact handling separate from page-rendering components.

- Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-01, [f111dc38b0fd:app/api/contact/route.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/f111dc38b0fd34a2908181492709335b91f7afb4/app/api/contact/route.ts).

<a id="source-r127-b04"></a>

### R127-B04

**Repository:** R127 - Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added token-protected cache revalidation with validated tag payloads, allowing authorized content refresh requests to invalidate selected Next.js cache entries through an API.

- Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [f111dc38b0fd:app/api/revalidate/route.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/f111dc38b0fd34a2908181492709335b91f7afb4/app/api/revalidate/route.ts).

<a id="source-r127-b08"></a>

### R127-B08

**Repository:** R127 - Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Automated local audio transcription with Whisper and date-based output paths, skipping existing transcripts so repeated media-processing runs preserve previously generated text artifacts.

- Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [a101654cda04:scripts/media/transcribe-m4a-to-repo.sh](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/a101654cda0447da0c1ebdc475b940d60caea21c/scripts/media/transcribe-m4a-to-repo.sh).

<a id="source-r127-b09"></a>

### R127-B09

**Repository:** R127 - Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

**Approved original candidate:** Added transcript import with paired-audio ordering and content-derived filenames, providing dry-run review before copying dated transcript artifacts into the publishing workspace.

- Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-25, [4a6466261cbe:scripts/media/copy-transcripts-to-repo.sh](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/4a6466261cbeec0e5151c30481adfc17aba12c50/scripts/media/copy-transcripts-to-repo.sh).

<a id="source-src-aws-01"></a>

### SRC-AWS-01

**Source:** `resume-data.ts` -> `awsEngineeringProject.bullets[0]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Configured Terraform provisioning for an AWS EC2 t2.micro instance, including instance naming and IP/ID outputs.

**Status:** limited practice entry, May - Jun 2024. Retained verbatim from `awsEngineeringProject`; confirm it before submitting an AWS-focused application. The source points to [terraform-deploys](https://github.com/Kevin-Mok/terraform-deploys); this project is absent from the approved bank.

<a id="source-src-aws-02"></a>

### SRC-AWS-02

**Source:** `resume-data.ts` -> `awsEngineeringProject.bullets[1]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Organized declarative infrastructure configuration into provider settings, variables, and outputs to expose instance details after provisioning.

**Status:** limited practice entry, May - Jun 2024. Retained verbatim from `awsEngineeringProject`; confirm it before submitting an AWS-focused application. The source points to [terraform-deploys](https://github.com/Kevin-Mok/terraform-deploys); this project is absent from the approved bank.

<a id="source-src-mkt-01"></a>

### SRC-MKT-01

**Source:** `resume-data.ts` -> `digitalMarketplaceExperience.bullets[1]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Managed escrow for transactions over $5,000, earning 1000+ verified customer vouches with a 0% unresolved dispute rate.

**Status:** unquantified summary of an existing marketplace responsibility. Employment label and dates are retained from the source; its numeric business-outcome claims are excluded.

<a id="source-src-mkt-02"></a>

### SRC-MKT-02

**Source:** `resume-data.ts` -> `digitalMarketplaceExperience.bullets[2]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Ran end-to-end marketplace operations, including pricing and payment risk controls, reducing fulfillment latency by 50% through the automation of rapid digital delivery systems.

**Status:** unquantified summary of an existing marketplace responsibility. Employment label and dates are retained from the source; its numeric business-outcome claims are excluded.

<a id="source-src-mkt-03"></a>

### SRC-MKT-03

**Source:** `resume-data.ts` -> `digitalMarketplaceExperience.bullets[3]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Increased profit margins by 25% through fair-value pricing and product bundles that filtered low-intent leads.

**Status:** unquantified summary of an existing marketplace responsibility. Employment label and dates are retained from the source; its numeric business-outcome claims are excluded.

<a id="source-src-mkt-04"></a>

### SRC-MKT-04

**Source:** `resume-data.ts` -> `digitalMarketplaceExperience.bullets[4]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Implemented middleman verification checks, reducing fraud exposure and bringing chargeback risk close to zero.

**Status:** unquantified summary of an existing marketplace responsibility. Employment label and dates are retained from the source; its numeric business-outcome claims are excluded.

<a id="source-src-mkt-05"></a>

### SRC-MKT-05

**Source:** `resume-data.ts` -> `digitalMarketplaceExperience.bullets[5]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Standardized P&L tracking and payment records, achieving 100% data reconciliation between fulfillment logs and bank statements.

**Status:** unquantified summary of an existing marketplace responsibility. Employment label and dates are retained from the source; its numeric business-outcome claims are excluded.

<a id="source-src-rh-01"></a>

### SRC-RH-01

**Source:** `resume-data.ts` -> `redHatCloudExperience.bullets[0]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Contributed Go and Java changes to the Kogito ecosystem, spanning Kubernetes operators, runtimes, deployment tooling, and container images.

**Reference:** Red Hat, Cloud/Software Engineer Intern, May 2020 - Aug 2021. The reference PDF independently repeats the broad contribution and onboarding-guide statements. The source links its engineering contributions to [this supplied contribution record](https://gist.github.com/Kevin-Mok/1652af7a7574c36abaf0ff7509756234#file-red-hat-contributions-md). That linked record was not re-audited for this master.

<a id="source-src-rh-02"></a>

### SRC-RH-02

**Source:** `resume-data.ts` -> `redHatCloudExperience.bullets[1]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Added Kubernetes startup probe support and corrected probe configuration for operator-managed Java services.

**Reference:** Red Hat, Cloud/Software Engineer Intern, May 2020 - Aug 2021. The reference PDF independently repeats the broad contribution and onboarding-guide statements. The source links its engineering contributions to [this supplied contribution record](https://gist.github.com/Kevin-Mok/1652af7a7574c36abaf0ff7509756234#file-red-hat-contributions-md). That linked record was not re-audited for this master.

<a id="source-src-rh-03"></a>

### SRC-RH-03

**Source:** `resume-data.ts` -> `redHatCloudExperience.bullets[2]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Implemented Helm deployment templates and configuration for PostgreSQL, Kafka, and Prometheus integration.

**Reference:** Red Hat, Cloud/Software Engineer Intern, May 2020 - Aug 2021. The reference PDF independently repeats the broad contribution and onboarding-guide statements. The source links its engineering contributions to [this supplied contribution record](https://gist.github.com/Kevin-Mok/1652af7a7574c36abaf0ff7509756234#file-red-hat-contributions-md). That linked record was not re-audited for this master.

<a id="source-src-rh-04"></a>

### SRC-RH-04

**Source:** `resume-data.ts` -> `redHatCloudExperience.bullets[3]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Fixed ConfigMap property parsing to preserve embedded equals signs, with regression tests.

**Reference:** Red Hat, Cloud/Software Engineer Intern, May 2020 - Aug 2021. The reference PDF independently repeats the broad contribution and onboarding-guide statements. The source links its engineering contributions to [this supplied contribution record](https://gist.github.com/Kevin-Mok/1652af7a7574c36abaf0ff7509756234#file-red-hat-contributions-md). That linked record was not re-audited for this master.

<a id="source-src-rh-05"></a>

### SRC-RH-05

**Source:** `resume-data.ts` -> `redHatCloudExperience.bullets[4]`. Retained reference statement; not an approved bank candidate.

**Original source statement:** Authored a developer onboarding guide covering local setup, debugging, testing, and contribution workflows.

**Reference:** Red Hat, Cloud/Software Engineer Intern, May 2020 - Aug 2021. The reference PDF independently repeats the broad contribution and onboarding-guide statements. The source links its engineering contributions to [this supplied contribution record](https://gist.github.com/Kevin-Mok/1652af7a7574c36abaf0ff7509756234#file-red-hat-contributions-md). That linked record was not re-audited for this master.

## Deliberately excluded claims and categories

- No senior/staff engineer, engineering manager, ML researcher, data scientist, security engineer, DBA, production SRE, or specialist LLM engineer variant is added without the corresponding evidence.
- No RAG, fine-tuning, Boto3, Lambda, Airflow, Spark, LangChain, Zendesk, Guru, phone queue, or certification claim is inferred from a broad category label.
- The reference contains additional legacy project claims, including an AI command-line workflow, local chess LLM tooling, and Rarity Surf. They are not expanded into new contribution claims because they are absent from this approved bank.
- Personal repositories do not become employment. Preparing extension release assets does not become store publication. Blockchain verification code does not become investing performance.
- No one-page fit, ATS success, current vacancy match, or hiring outcome is promised. Render and inspect the selected variant through the portfolio PDF workflow before submitting it.

## Maintenance

When a new approved candidate or verified work fact arrives, update the source registry and then the affected variant blocks and word counts. Preserve all 25 integrated catalog IDs and their download filenames. Origin labels describe how each draft entered this reference, not whether it is available on the website. Keep source IDs and scope notes outside recruiter-facing copy.
````

</reference_document>

### contribution-evidence-bank

<reference_document id="contribution-evidence-bank" path="/home/kevin/coding/portfolio-site/docs/prompts/gpt-bullet-bank.md" sha256="06109a4db84e2668103a853e1fec42547fd8b6bae7e483268ae9f37853051e04">

````markdown
# Approved résumé candidate bullet bank

These candidates use committed source with verified ancestry to live refs of public repositories on 2026-11-04. This is contribution evidence, not proof of sole ownership, employment, deployment, customers, revenue, measured gains or independent manual authorship. Tests referenced below were inspected, not run for this audit. Private and publication-unverified candidates stay out of this attachment. Candidates are raw material; select and shorten for one target résumé. Category tags describe the candidate evidence, not a certification or expertise claim.

## R001 — Kevin-Mok/Kevin-Mok

Purpose: GitHub profile README and contribution graph generator. Contribution dates: 2026-01-28 to 2026-03-11. Technologies: Python, GitHub Pages. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 2. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R001-B01** — Created a Python CLI that parses saved GitHub contribution calendar HTML and generates a local SVG graph for a selected date range.
  - Category: Developer Tools / Platform Engineering. Secondary: Automation / Data Pipelines. Words: 22.
  - Evidence: Kevin Mok, 2026-03-11, [2dfe2ce7bf83:scripts/generate_contribution_graph.py](https://github.com/Kevin-Mok/Kevin-Mok/blob/2dfe2ce7bf8368c074f255db35df27b8b91d9601/scripts/generate_contribution_graph.py).
- **R001-B02** — Added regression tests for SVG line endpoints, checking that circles align with the generated graph coordinates in the rendered image.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 20.
  - Evidence: Kevin Mok, 2026-03-11, [a4df2113e86d:tests/test_generate_contribution_graph.py](https://github.com/Kevin-Mok/Kevin-Mok/blob/a4df2113e86dd76393c9801133046d6d7487ac4b/tests/test_generate_contribution_graph.py).

## R003 — Kevin-Mok/ai-alpha-build-log

Purpose: AI Alpha blog and editorial site. Contribution dates: 2026-03-19 to 2026-03-22. Technologies: Next.js, TypeScript, PostgreSQL. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 3. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R003-B01** — Built a Next.js blog route that renders published posts, related content, table of contents, metadata, and static slug parameters.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 19.
  - Evidence: Kevin Mok, 2026-03-20, [aff2674c0cbf:app/blog/[slug]/page.tsx](https://github.com/Kevin-Mok/ai-alpha-build-log/blob/aff2674c0cbfb3984109a001c74710b59046acdf/app/blog/[slug]/page.tsx).
- **R003-B02** — Added an RSS endpoint that serializes public post titles, canonical links, excerpts, and publication dates for feed readers.
  - Category: Web Development. Secondary: Backend / API Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-20, [aff2674c0cbf:app/feed.xml/route.ts](https://github.com/Kevin-Mok/ai-alpha-build-log/blob/aff2674c0cbfb3984109a001c74710b59046acdf/app/feed.xml/route.ts).
- **R003-B03** — Implemented a protected inquiry administration page that retrieves submissions through the repository layer and presents a responsive review queue.
  - Category: Backend / API Engineering. Secondary: Web Development. Words: 19.
  - Evidence: Kevin Mok, 2026-03-20, [aff2674c0cbf:app/admin/inquiries/page.tsx](https://github.com/Kevin-Mok/ai-alpha-build-log/blob/aff2674c0cbfb3984109a001c74710b59046acdf/app/admin/inquiries/page.tsx).

## R015 — Kevin-Mok/auto-refresh-extension

Purpose: Remembered-page refresh Chrome extension. Contribution dates: 2026-10-21 to 2026-10-21. Technologies: JavaScript, Chrome Manifest V3. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 3. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R015-B01** — Implemented per-page remembered refresh intervals in a Manifest V3 Chrome extension, allowing exact pages to reuse saved timer rules.
  - Category: Developer Tools / Platform Engineering. Secondary: Frontend Engineering. Words: 19.
  - Evidence: Kevin Mok, 2026-10-21, [563a4c0989d0:src/background.js](https://github.com/Kevin-Mok/auto-refresh-extension/blob/563a4c0989d00ddc23a90beefa814836e3995d39/src/background.js).
- **R015-B02** — Added a toolbar countdown on the extension action badge so users can see the remaining refresh time while a tab timer runs.
  - Category: Frontend Engineering. Secondary: Developer Tools / Platform Engineering. Words: 22.
  - Evidence: Kevin Mok, 2026-10-21, [e74a1f64c9b8:src/background.js](https://github.com/Kevin-Mok/auto-refresh-extension/blob/e74a1f64c9b86a3b3870bea91e5f1ff6361814d5/src/background.js).
- **R015-B03** — Prepared Chrome Web Store release assets and a Python packaging script that collects extension files into a submission archive.
  - Category: Developer Tools / Platform Engineering. Secondary: Frontend Engineering. Words: 19.
  - Evidence: Kevin Mok, 2026-10-21, [18c09f1fe2f5:scripts/release.py](https://github.com/Kevin-Mok/auto-refresh-extension/blob/18c09f1fe2f5e2638c0d68dd76a55fbb23762c9c/scripts/release.py).

## R021 — Kevin-Mok/nextjs-chess-analytics

Purpose: Static Next.js chess analytics site and PGN ingestion. Contribution dates: 2026-03-16 to 2026-04-10. Technologies: Next.js, TypeScript, PGN. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 3. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R021-B01** — Built a static-data Next.js chess analytics site that renders game and insight pages from preprocessed PGN-derived JSON datasets.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-16, [4daefa539166:app/page.tsx](https://github.com/Kevin-Mok/nextjs-chess-analytics/blob/4daefa5391665a83f7e3e8d3b09006c26e6dc74d/app/page.tsx).
- **R021-B02** — Added a PGN ingestion filter that skips games with base time controls under 600 seconds before generating derived site data.
  - Category: Automation / Data Pipelines. Secondary: Python. Words: 20.
  - Evidence: Kevin Mok, 2026-03-20, [7a236e9df36e:lib/pgn.ts](https://github.com/Kevin-Mok/nextjs-chess-analytics/blob/7a236e9df36ea1d61fc98a5d22a855ddc9ab5227/lib/pgn.ts).
- **R021-B03** — Separated game ingestion from page rendering so the Next.js routes can consume derived JSON without parsing PGN at request time.
  - Category: Web Development. Secondary: Backend / API Engineering. Words: 20.
  - Evidence: Kevin Mok, 2026-03-16, [4daefa539166:scripts/ingest-pgn.ts](https://github.com/Kevin-Mok/nextjs-chess-analytics/blob/4daefa5391665a83f7e3e8d3b09006c26e6dc74d/scripts/ingest-pgn.ts); Kevin Mok, 2026-03-16, [4daefa539166:lib/data.ts](https://github.com/Kevin-Mok/nextjs-chess-analytics/blob/4daefa5391665a83f7e3e8d3b09006c26e6dc74d/lib/data.ts).

## R025 — Kevin-Mok/difference-array

Purpose: Difference Arrays Live Lesson teaching site. Contribution dates: 2026-04-27 to 2026-05-01. Technologies: Next.js, TypeScript, React. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 1. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R025-B01** — Built a browser lesson that demonstrates range updates as boundary marks followed by prefix-sum reconstruction, with interactive examples.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 18.
  - Evidence: Kevin Mok, 2026-04-27, [7081679743f4:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/difference-array/blob/7081679743f42f69bb3e7055c9e8477673da8a32/components/LessonFlowDeck.tsx).

## R031 — Kevin-Mok/self-hosted-infra-hardening

Purpose: Self-hosted VPS configuration and operations repository. Contribution dates: 2026-03-13 to 2026-03-19. Technologies: Shell, Nginx, Docker Compose, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 5. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R031-B01** — Defined Nginx virtual-host configs for personal sites and hosted services, mapping configured domains to their respective service routes.
  - Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-13, [bc82d420d522:configs/nginx/kevin-mok.com.conf](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/nginx/kevin-mok.com.conf).
- **R031-B02** — Added Docker Compose configuration for the Toronto Zoo blog and matching Nginx host routing for the VPS service.
  - Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 18.
  - Evidence: Kevin Mok, 2026-03-13, [bc82d420d522:configs/docker/zoo-blog/docker-compose.yml](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/docker/zoo-blog/docker-compose.yml); Kevin Mok, 2026-03-13, [bc82d420d522:configs/nginx/torontozooreport.com.conf](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/bc82d420d522a0219903e6dcd438896c3438d5c9/configs/nginx/torontozooreport.com.conf).
- **R031-B03** — Added Gitea state-audit and incident-capture shell scripts to collect service status and preserve evidence during operational investigations and response.
  - Category: Developer Tools / Platform Engineering. Secondary: Automation / Data Pipelines. Words: 19.
  - Evidence: Kevin Mok, 2026-03-18, [04ae5d4dfd3d:scripts/audit-gitea-state.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/04ae5d4dfd3db134d6863be3bebba35cc9245d41/scripts/audit-gitea-state.sh); Kevin Mok, 2026-03-18, [04ae5d4dfd3d:scripts/capture-gitea-incident.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/04ae5d4dfd3db134d6863be3bebba35cc9245d41/scripts/capture-gitea-incident.sh).
- **R031-B04** — Documented a Gitea spam-induced latency incident with dated evidence, remediation guidance, and recovery steps for service operators maintaining the Git host.
  - Category: AWS / Cloud. Secondary: Developer Tools / Platform Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-03-18, [af14fa51c19b:docs/incidents/2026-03-18-gitea-spam-induced-latency.md](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/af14fa51c19b4eed81b0e41c9ebe50bfc80736ed/docs/incidents/2026-03-18-gitea-spam-induced-latency.md).
- **R031-B05** — Added Android Termux SSH setup, hardening, and diagnostic scripts with a runbook for phone-to-home remote access to the self-hosted services.
  - Category: Developer Tools / Platform Engineering. Secondary: Automation / Data Pipelines. Words: 20.
  - Evidence: Kevin Mok, 2026-03-19, [9ba907aa71c7:scripts/setup-phone-ssh.sh](https://github.com/Kevin-Mok/self-hosted-infra-hardening/blob/9ba907aa71c72ed65fd9a8441cd9fae7af3a8a39/scripts/setup-phone-ssh.sh).

## R049 — Kevin-Mok/leetcode

Purpose: Algorithm practice with Python solutions, local harnesses and documentation automation.. Contribution dates: 2022-05-13T16:21:03-04:00 to 2026-04-22T17:17:08-04:00. Technologies: Python, unittest, heapq, deque, GraphQL. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R049-B01** — Implemented recursive inorder traversal for a binary-tree exercise, visiting left subtree, root and right subtree with explicit handling for empty nodes.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-31, [3fc8f6eac3f1:binary-tree/94-binary-tree-inorder-traversal.py](https://github.com/Kevin-Mok/leetcode/blob/3fc8f6eac3f17dbc33451911c9e69c204aa021c3/binary-tree/94-binary-tree-inorder-traversal.py).
- **R049-B02** — Solved an in-place string reversal exercise with opposing pointers, adding a local runner that displays expected results and readable mismatch diffs.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-31, [aabffdaaf188:strings/344-reverse-string.py](https://github.com/Kevin-Mok/leetcode/blob/aabffdaaf18845d15249aaeae5693f4de8a801fb/strings/344-reverse-string.py).
- **R049-B03** — Implemented sorted-array squaring with a two-pointer traversal, comparing endpoint magnitudes and filling the output backwards to preserve ascending result order.
  - Category: Python. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-04-01, [5b7fc5dcfe44:strings/977-squares-of-a-sorted-array.py](https://github.com/Kevin-Mok/leetcode/blob/5b7fc5dcfe44ff886aacb8efa28169ea37ffed9f/strings/977-squares-of-a-sorted-array.py).
- **R049-B04** — Built a streaming moving-average exercise with a deque and running sum, evicting expired values before calculating each bounded-window result locally.
  - Category: Python. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-04-02, [1ebb15b781c7:queue/moving-average-from-data-stream.py](https://github.com/Kevin-Mok/leetcode/blob/1ebb15b781c70a2231ac28e16799dcd9c405b3e7/queue/moving-average-from-data-stream.py).
- **R049-B05** — Implemented binary-search insertion lookup for sorted arrays, returning either the matching position or the remaining lower bound when no match exists.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-03, [25de11643918:binary-search/search-insert-position.py](https://github.com/Kevin-Mok/leetcode/blob/25de11643918dee8d07681d1c77e877d02bacf41/binary-search/search-insert-position.py).
- **R049-B06** — Answered bounded-sum subsequence queries with sorted prefix sums and binary search, locating how many smallest elements fit within each query limit.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-04, [5781223def5f:binary-search/longest-subsequence-with-limited-sum.py](https://github.com/Kevin-Mok/leetcode/blob/5781223def5fe8025a32722d3fb624ddb268be6c/binary-search/longest-subsequence-with-limited-sum.py).
- **R049-B07** — Solved the minimum stick-connection exercise with heapq, repeatedly merging the two smallest lengths and accumulating the resulting connection cost until completion.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-07, [541347e25684:heap/1167-minimum-cost-to-connect-sticks.py](https://github.com/Kevin-Mok/leetcode/blob/541347e25684cc9a5ed6fc83ccc07dd3c2fd685b/heap/1167-minimum-cost-to-connect-sticks.py).
- **R049-B08** — Implemented fixed-size sliding-window practice using incremental sum updates, rejecting invalid window lengths and comparing consecutive windows without recomputing every complete sum.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-22, [bf5a8e9c93ef:sliding-window/1-best-k-day-step-streak.py](https://github.com/Kevin-Mok/leetcode/blob/bf5a8e9c93efd50aae33cbe4522f619e87749b26/sliding-window/1-best-k-day-step-streak.py).
- **R049-B09** — Automated problem documentation from tracked solution files and LeetCode metadata, grouping exercises by category and identifying available local harnesses and tests.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-04-07, [04a9ee0c188f:scripts/update_readme.py](https://github.com/Kevin-Mok/leetcode/blob/04a9ee0c188ff3ff06cbd35be9f20e7585b14a10/scripts/update_readme.py).
- **R049-B10** — Added a GraphQL catalog downloader that normalizes problem identifiers and metadata into sorted JSON, providing a local reference for practice tooling.
  - Category: Automation / Data Pipelines. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-04-01, [f15e94a8fa43:scripts/download_problem_catalog.py](https://github.com/Kevin-Mok/leetcode/blob/f15e94a8fa43acbf9c55596091fdfb05fefc0e34/scripts/download_problem_catalog.py).

## R053 — Kevin-Mok/java-lesson-3

Purpose: Interactive Java robotics/OOP lesson applications, including an independently rewritten same-remote iteration R054.. Contribution dates: 2026-08-07T12:57:13-04:00 to 2026-08-12T13:58:48-04:00. Technologies: Next.js, React, TypeScript, Java, Judge0, localStorage. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 3. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R053-B08** — Implemented a Judge0 execution adapter with bounded polling, reporting compiler output and runtime status while returning a configuration fallback when execution is unavailable.
  - Category: Backend / API Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-08-12, [4b18c111809d:lib/java-runner/judge0.ts](https://github.com/Kevin-Mok/java-lesson-3/blob/4b18c111809d20b9eea96322f95dd2e4851232cc/lib/java-runner/judge0.ts).
- **R053-B09** — Added syntax-aware Java support with highlighted reference material and task scaffolding, separating instructional syntax examples from the learner’s required implementation work.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-12, [6ed6f8fdfe3f:components/SyntaxReference.tsx](https://github.com/Kevin-Mok/java-lesson-3/blob/6ed6f8fdfe3f811e1aa3f1b479ffc490f20ecb46/components/SyntaxReference.tsx).
- **R053-B10** — Built a persistent lesson timer with pause, resume and reset controls, accounting for elapsed wall time from stored accumulated seconds and start timestamps.
  - Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-08-12, [4b18c111809d:hooks/useLessonTimer.ts](https://github.com/Kevin-Mok/java-lesson-3/blob/4b18c111809d20b9eea96322f95dd2e4851232cc/hooks/useLessonTimer.ts).

## R055 — Kevin-Mok/java-lesson-4

Purpose: Java robot modes lesson with structured feedback, persistent progress and teacher guidance.. Contribution dates: 2026-08-19T09:55:07-04:00 to 2026-08-19T12:08:10-04:00. Technologies: Next.js, React, TypeScript, Java, Vitest, localStorage. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R055-B01** — Built an eight-section Java robot-modes lesson with typed activities and guided checkpoints, combining concept explanations, code tasks and prediction exercises in React.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:data/lesson.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/data/lesson.ts).
- **R055-B02** — Implemented concept-answer checking with normalized aliases and minimum evidence thresholds, returning both matched concepts and missing ideas for focused learner feedback.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/answer-check.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/answer-check.ts).
- **R055-B03** — Added comment-stripped Java pattern checks with required and forbidden structures, preventing commented examples from satisfying the lesson’s expected safety-rule requirements locally.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/answer-check.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/answer-check.ts).
- **R055-B04** — Validated lesson structure with unique section identifiers, complete teacher-guide fields and a fixed time budget, surfacing incomplete curriculum definitions before use.
  - Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/lesson-validation.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/lesson-validation.ts).
- **R055-B05** — Sanitized versioned lesson progress loaded from localStorage, validating answer records, feedback objects and timer fields before restoring learner interaction state locally.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/storage.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/storage.ts).
- **R055-B06** — Added explicit progress-reset behavior that removes the lesson’s saved storage key, allowing learners to restart activities without retaining prior answers or timers.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:lib/storage.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/lib/storage.ts).
- **R055-B07** — Paced the safe-drive guided build through incremental checkpoints, separating prediction, scaffolding, guarded execution and final assembly into smaller coding tasks for learners.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-08-19, [318e99ac66e8:data/lesson.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/318e99ac66e8123e19e7996485007811e8610181/data/lesson.ts).
- **R055-B08** — Added a transferable enum exercise using a different example domain, checking whether learners could apply robot-mode concepts beyond the original lesson wording.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-08-19, [878bcd77adb0:data/lesson.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/878bcd77adb08ef4ccd341c1bffc2162d470ad9f/data/lesson.ts).
- **R055-B09** — Introduced syntax coloring for Java code blocks through shared lesson rendering, distinguishing language elements inside examples and learner-facing model answers consistently.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [7e08f348646d:components/LessonApp.tsx](https://github.com/Kevin-Mok/java-lesson-4/blob/7e08f348646d240870ad421887d4d94632489a1d/components/LessonApp.tsx).
- **R055-B10** — Added regression fixtures for answer validation, persisted progress and lesson structure, defining expected feedback behavior alongside the interactive robotics teaching interface.
  - Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-08-19, [d2fc6e47e047:tests/answer-check.test.ts](https://github.com/Kevin-Mok/java-lesson-4/blob/d2fc6e47e047f1e41a92be0e04d805d6bb6c9ffc/tests/answer-check.test.ts).

## R057 — Kevin-Mok/maxfield-academy

Purpose: Student sliding-window practice scaffolds with deliberately unimplemented solution functions.. Contribution dates: 2026-04-22T10:14:55-04:00 to 2026-04-22T11:14:06-04:00. Technologies: Python, unittest, argparse. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 3. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R057-B01** — Created Python sliding-window practice scaffolds with explicit example and edge-case fixtures, defining expected behavior while leaving student solution functions deliberately unimplemented.
  - Category: Python. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-22, [b1177ecfa4ce:sliding-window/1-best-k-day-step-streak.py](https://github.com/Kevin-Mok/maxfield-academy/blob/b1177ecfa4ce81e274d63f8609c5a8c788d40718/sliding-window/1-best-k-day-step-streak.py).
- **R057-B02** — Added structured exception capture to practice runners, preserving tracebacks and distinguishing missing student implementations from unexpected runtime failures in example and test modes.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-04-22, [1aa1ba5d61cf:sliding-window/1-best-k-day-step-streak.py](https://github.com/Kevin-Mok/maxfield-academy/blob/1aa1ba5d61cfb0db64b3de18260742135661902b/sliding-window/1-best-k-day-step-streak.py).
- **R057-B03** — Defined fixed-window practice cases for invalid sizes, boundary windows and negative values, providing reproducible assertions for learners to complete the supplied algorithm scaffold.
  - Category: Python. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-04-22, [b1177ecfa4ce:sliding-window/1-best-k-day-step-streak.py](https://github.com/Kevin-Mok/maxfield-academy/blob/b1177ecfa4ce81e274d63f8609c5a8c788d40718/sliding-window/1-best-k-day-step-streak.py).

## R079 — Kevin-Mok/nomar-trading-club-membership-site

Purpose: Next.js landing page for a trading-education community with external membership links.. Contribution dates: 2026-01-23T10:42:02-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Next.js, React, TypeScript, Tailwind CSS, IntersectionObserver. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 8. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R079-B01** — Implemented data-driven membership pricing cards with tier-specific Discord and Whop destinations, routing visitors from the landing page to the configured external signup links.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:components/Pricing.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/components/Pricing.tsx); Kevin Mok, 2026-01-25, [12599b023ada:components/Pricing.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/12599b023ada1aa183e64fd2b9a05069ba1d7d5f/components/Pricing.tsx).
- **R079-B02** — Centralized community navigation, membership tiers and legal-page links in typed site configuration, keeping repeated landing-page content consistent across the corresponding React components.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-25, [77a4e576c8bc:lib/site.ts](https://github.com/Kevin-Mok/nomar-stocks/blob/77a4e576c8bc2c88619439674387c7b058f25fd8/lib/site.ts).
- **R079-B03** — Built responsive header navigation with a React mobile-menu toggle and scroll-aware presentation, preserving access to pricing and section links across screen sizes.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:components/Header.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/components/Header.tsx).
- **R079-B04** — Rendered frequently asked questions with native details and summary elements, mapping shared configuration into expandable answers without adding a separate disclosure-state implementation.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:components/FAQ.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/components/FAQ.tsx).
- **R079-B05** — Generated branded Open Graph images with Next.js ImageResponse and local logo assets, supplying image metadata for social sharing previews of the community website.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-01-23, [d447b22aace1:app/opengraph-image.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/d447b22aace1908d68dc23c5c057b0d967d23f1c/app/opengraph-image.tsx).
- **R079-B06** — Defined page-title templates, Open Graph fields and Twitter card metadata through Next.js metadata configuration, reusing the site’s central identity and description values.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-23, [d46fc8c44536:app/layout.tsx](https://github.com/Kevin-Mok/nomar-stocks/blob/d46fc8c44536ccac704baa0eb7e2c3ad1b2ae175/app/layout.tsx).
- **R079-B07** — Removed incompatible runtime URL derivation from shared site configuration, replacing it with an explicit site address so metadata construction avoided the reported edge-runtime dependency.
  - Category: Web Development. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-01-23, [fa62c41fce53:lib/site.ts](https://github.com/Kevin-Mok/nomar-stocks/blob/fa62c41fce5314542ef5a9c306183b0ac2e57029/lib/site.ts).
- **R079-B08** — Implemented viewport-triggered visibility hooks with IntersectionObserver cleanup, supporting configurable one-time or repeat entry behavior for animated landing-page elements in the React interface.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-23, [b634d59a46ee:hooks/useScrollAnimation.ts](https://github.com/Kevin-Mok/nomar-stocks/blob/b634d59a46eeb2e5c691ebc573f81c5169145e0d/hooks/useScrollAnimation.ts).

## R081 — Kevin-Mok/online-ping-cog

Purpose: Red Discord Bot presence-notification cog.. Contribution dates: 2025-11-01T16:39:06-04:00 to 2025-11-06T08:00:38-05:00. Technologies: Python, discord.py, Red Discord Bot. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 4. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R081-B01** — Implemented Discord presence subscriptions with per-guild target configuration, notifying registered requesters when tracked members enter the selected online or status-change notification mode.
  - Category: Python. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2025-11-01, [d357914fc16d:onlineping/onlineping.py](https://github.com/Kevin-Mok/online-ping-cog/blob/d357914fc16d7e50ec0f65823050ed67215c2b8f/onlineping/onlineping.py).
- **R081-B02** — Added requester-specific mention preferences to presence alerts, storing opt-in settings through Red configuration so notifications could include names without always pinging subscribers.
  - Category: Python. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2025-11-02, [3f11f6d236b4:onlineping/onlineping.py](https://github.com/Kevin-Mok/online-ping-cog/blob/3f11f6d236b4578313e6e0e45377eccd4318b1cb/onlineping/onlineping.py).
- **R081-B03** — Throttled repeated presence alerts with monotonic timestamps and configurable per-target cooldowns, limiting notification frequency across rapid status changes within each Discord guild.
  - Category: Python. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2025-11-06, [eedbdd9fc64d:onlineping/onlineping.py](https://github.com/Kevin-Mok/online-ping-cog/blob/eedbdd9fc64d2941e48081faed8061255b850ae5/onlineping/onlineping.py).
- **R081-B04** — Added human-readable cooldown parsing for seconds, minutes and hours, exposing administrator controls that persist notification timing preferences in each guild’s bot configuration.
  - Category: Python. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2025-11-06, [eedbdd9fc64d:onlineping/onlineping.py](https://github.com/Kevin-Mok/online-ping-cog/blob/eedbdd9fc64d2941e48081faed8061255b850ae5/onlineping/onlineping.py).

## R082 — Kevin-Mok/openclaw

Purpose: Local job-operations proof of concept with fixture ingestion and browser-backed news/job synchronization.. Contribution dates: 2026-03-12T16:14:57-04:00 to 2026-03-13T15:54:24-04:00. Technologies: TypeScript, Node.js, SQLite, Vitest, OpenClaw browser adapter, pass. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R082-B01** — Built fixture-driven job ingestion with normalized duplicate keys and SQLite upserts, merging repeated leads while retaining source and review information for local triage workflows.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/pipeline.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/pipeline.ts).
- **R082-B02** — Implemented location and requirement policy checks with explicit review states, flagging uncertain eligibility and suspicious signals before selecting candidate jobs for manual consideration locally.
  - Category: Backend / API Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/policy.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/policy.ts).
- **R082-B03** — Preserved manual approval and application states when duplicate job evidence arrived, preventing later ingestion from resetting completed human review decisions in the local pipeline.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/policy.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/policy.ts).
- **R082-B04** — Added résumé-variant routing against a local catalog, recording candidate fit and evidence gaps instead of treating a suggested résumé match as verified qualification.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-12, [d1c8a3fd6627:src/core/routing.ts](https://github.com/Kevin-Mok/openclaw/blob/d1c8a3fd662733b1c87577511963987ffb015cc5/src/core/routing.ts).
- **R082-B05** — Implemented browser-backed job-alert synchronization with bounded page traversal and duplicate-only stopping, storing run status and normalized leads for later human review locally.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-13, [32a8f56be8ec:src/core/indeed-sync.ts](https://github.com/Kevin-Mok/openclaw/blob/32a8f56be8ec80c731fa43db4f25f79f97dc13c6/src/core/indeed-sync.ts).
- **R082-B06** — Tracked Discord feed deliveries alongside job synchronization records, recording per-target sends so repeated ingestion could avoid sending the same prospective lead again unnecessarily.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-13, [32a8f56be8ec:src/db/store.ts](https://github.com/Kevin-Mok/openclaw/blob/32a8f56be8ec80c731fa43db4f25f79f97dc13c6/src/db/store.ts).
- **R082-B07** — Integrated pass-backed credential reads and writes through subprocess interfaces, supplying persistent browser-login configuration without placing account passwords directly in committed alert configuration files.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-13, [24433fc9f3c4:src/core/indeed-auth.ts](https://github.com/Kevin-Mok/openclaw/blob/24433fc9f3c4c8496b8181f6047d61cca104c68e/src/core/indeed-auth.ts).
- **R082-B08** — Added browser-backed news synchronization with topic matching, freshness and engagement scoring, producing ranked local briefs and discovery candidates from tracked account snapshots.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-13, [33706fe4acb5:src/core/x-news-sync.ts](https://github.com/Kevin-Mok/openclaw/blob/33706fe4acb5cc22cb346d80d875337e4a593a7a/src/core/x-news-sync.ts).
- **R082-B09** — Implemented blocked-page detection and partial-error recording for job synchronization, keeping surviving leads when individual detail pages fail while distinguishing unsuccessful whole-run retrieval attempts.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-13, [32a8f56be8ec:src/core/indeed-sync.ts](https://github.com/Kevin-Mok/openclaw/blob/32a8f56be8ec80c731fa43db4f25f79f97dc13c6/src/core/indeed-sync.ts).
- **R082-B10** — Added fixture-based news synchronization regressions for followed accounts, timeline parsing, watchlist discovery and repeated deliveries, defining adapter behavior without requiring live accounts.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-13, [33706fe4acb5:tests/x-news.test.ts](https://github.com/Kevin-Mok/openclaw/blob/33706fe4acb5cc22cb346d80d875337e4a593a7a/tests/x-news.test.ts); Kevin Mok, 2026-03-13, [721347d042ec:fixtures/x/following-kev-mok.html](https://github.com/Kevin-Mok/openclaw/blob/721347d042ec7cd99d55daffecde48a6ecd4e743/fixtures/x/following-kev-mok.html).

## R085 — Kevin-Mok/nextjs-portfolio-showcase

Purpose: Customized Next.js portfolio, résumé document pipeline and academic record explorer.. Contribution dates: 2026-01-11T13:06:10-05:00 to 2026-10-29T14:09:10-04:00. Technologies: Next.js, React, TypeScript, Node.js, headless Chrome, CSS, PDF metrics. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R085-B01** — Implemented résumé rendering from typed data and reusable React sections, applying document-style typography and print rules while retaining an interactive portfolio presentation.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-01-11, [48a5803ffb46:components/tiles/content/ResumeContent.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/48a5803ffb46f3bc707fdfa4ca9fb6eeff79e32a/components/tiles/content/ResumeContent.tsx).
- **R085-B02** — Automated variant-specific résumé PDF generation with headless Chrome, constructing render URLs and waiting for the local Next.js server before printing each configured document.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-02-18, [105d409be68e:scripts/generate-resume-pdfs.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/105d409be68e364ae3a4125fbbac8fde6d112bb0/scripts/generate-resume-pdfs.mjs).
- **R085-B03** — Built iterative PDF layout calibration using measured geometry and baseline whitespace targets, adjusting per-variant print variables through bounded regeneration cycles with explicit convergence checks.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-02-20, [c2167e7c6853:scripts/calibrate-resume-layout.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/c2167e7c68538e71b41b1d62bad5ef712c7cf55a/scripts/calibrate-resume-layout.mjs).
- **R085-B04** — Added content fingerprints and a versioned PDF manifest to select regeneration work, skipping unchanged résumé variants while detecting relevant source and styling changes locally.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-02-21, [caeb63e0396d:scripts/generate-resume-pdfs.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/caeb63e0396d75041afb970822711c0593cc2b1a/scripts/generate-resume-pdfs.mjs).
- **R085-B05** — Built an academic-record explorer with typed course data, filter controls and sortable columns, allowing subject, year and verified-language views without changing the underlying records.
  - Category: Frontend Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-10-29, [c9266ee1624b:components/academics/AcademicExplorer.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/c9266ee1624bf6b6b5a98f37d8238c66bd3b2f41/components/academics/AcademicExplorer.tsx).
- **R085-B06** — Implemented credit-weighted course summaries with explicit exclusions for nonnumeric and zero-credit outcomes, labeling converted grade equivalents separately from an official cumulative academic GPA.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-29, [c9266ee1624b:lib/academics.ts](https://github.com/Kevin-Mok/portfolio-site/blob/c9266ee1624bf6b6b5a98f37d8238c66bd3b2f41/lib/academics.ts).
- **R085-B07** — Aligned mobile parallax theme controls with shared portfolio state, connecting accent selections and theme updates across the mobile settings interface and common context.
  - Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-02-16, [ba704b8b9d39:components/layout/parallax/sections/ParallaxThemeSettingsSection.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/ba704b8b9d3971a8619107346945c6dcb65f3d85/components/layout/parallax/sections/ParallaxThemeSettingsSection.tsx).
- **R085-B08** — Added canonical dated article routes with Next.js redirects from abbreviated legacy paths, preserving existing links while consolidating navigation on one Toronto Zoo page.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-02-28, [29bf55af507b:app/toronto-zoo/2/28/page.tsx](https://github.com/Kevin-Mok/portfolio-site/blob/29bf55af507b3ea2311f41cffd24e3ccbf9c9f2c/app/toronto-zoo/2/28/page.tsx).
- **R085-B09** — Fixed résumé PDF startup in nested worktrees by resolving the Next.js executable through ancestor directories, falling back to the command available on PATH when necessary.
  - Category: Developer Tools / Platform Engineering. Secondary: none. Words: 25.
  - Evidence: Kevin Mok, 2026-04-10, [13c2ecadb931:scripts/generate-resume-pdfs.mjs](https://github.com/Kevin-Mok/portfolio-site/blob/13c2ecadb931b83a851cd6c84d0c0612818d9f13/scripts/generate-resume-pdfs.mjs).
- **R085-B10** — Preserved bold introductory résumé emphasis through screen and print CSS selectors, ensuring generated document styling explicitly renders highlighted summary text with the intended weight.
  - Category: Frontend Engineering. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-04-15, [b51faa92494b:app/styles/13-resume-latex.css](https://github.com/Kevin-Mok/portfolio-site/blob/b51faa92494b2d60bbf5751e1a9c4e7f8068805e/app/styles/13-resume-latex.css).

## R092 — Kevin-Mok/scrape-weather-network

Purpose: Weather Network hourly forecast scraper and publisher. Contribution dates: 2026-10-20T16:41:08-04:00 to 2026-10-29T18:43:13-04:00. Technologies: Node.js, JavaScript, Chrome DevTools, systemd, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 5. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R092-B06** — Added validated publication and local-save sequencing, testing failure cases so unsuccessful publication does not silently replace previously saved forecast artifacts.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-10-20, [39a3c4cc3391:test/publication.test.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/39a3c4cc3391e99d958d382e2e1cecc056c568b2/test/publication.test.mjs).
- **R092-B07** — Created systemd service and timer setup for recurring scraping, with setup tests checking the generated execution configuration and scheduling workflow.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2026-10-20, [39a3c4cc3391:test/setup.test.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/39a3c4cc3391e99d958d382e2e1cecc056c568b2/test/setup.test.mjs).
- **R092-B08** — Verified Chrome sandbox readiness before forecast navigation, disabling cached redirects so the scraper avoids repeating stale cookie-issuance redirects during source retrieval.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-29, [b01622ead99b:src/browser.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/b01622ead99b2ee1a4c5da3912cfcbe7e644c90d/src/browser.mjs).
- **R092-B09** — Compared rendered hourly forecasts with structured page data before publication, rejecting disagreement so scraped output cannot silently combine conflicting source representations.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-29, [b01622ead99b:src/browser.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/b01622ead99b2ee1a4c5da3912cfcbe7e644c90d/src/browser.mjs).
- **R092-B10** — Recorded pending publication attempts and recovered interrupted-run evidence, writing explicit failure records so a terminated scraper does not leave an unexplained publication state.
  - Category: Automation / Data Pipelines. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-29, [b01622ead99b:src/publication-attempt.mjs](https://github.com/Kevin-Mok/scrape-weather-network/blob/b01622ead99b2ee1a4c5da3912cfcbe7e644c90d/src/publication-attempt.mjs).

## R095 — Kevin-Mok/sliding-window

Purpose: Interactive sliding-window programming lesson deck. Contribution dates: 2026-04-21T17:37:07-04:00 to 2026-04-23T13:19:09-04:00. Technologies: Next.js, React, TypeScript, Python examples, Java examples. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 6. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R095-B01** — Built a typed interactive lesson deck for sliding-window algorithms, separating presenter notes from student-facing prompts while preserving shared slide navigation and timing.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-04-21, [e116524a5044:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/sliding-window/blob/e116524a50444fdf0b194fbbfe31218e23ab11f2/components/LessonFlowDeck.tsx).
- **R095-B02** — Implemented phased problem workshops with preparation, student-work and explanation states, giving each phase a stable navigation target and contextual slide title.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-21, [e116524a5044:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/sliding-window/blob/e116524a50444fdf0b194fbbfe31218e23ab11f2/components/LessonFlowDeck.tsx).
- **R095-B03** — Added stepwise algorithm tracing with highlighted code lines, allowing the lesson interface to move through pointer changes alongside worked sliding-window examples.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-23, [b73609a8dc68:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/sliding-window/blob/b73609a8dc688759b1de62c9085ebb4a5a65b009/components/LessonFlowDeck.tsx).
- **R095-B04** — Added Python and Java solution switching within walkthroughs, keeping the active problem and trace context available when changing the displayed programming language.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-04-23, [b73609a8dc68:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/sliding-window/blob/b73609a8dc688759b1de62c9085ebb4a5a65b009/components/LessonFlowDeck.tsx).
- **R095-B05** — Created reference tables for variable-window traces, presenting pointer positions and running state beside the teaching material used to explain repeated window shrinking.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-04-22, [7a7e15217589:data/lessonFlow.ts](https://github.com/Kevin-Mok/sliding-window/blob/7a7e15217589faa6e1cda70d98585ccf53c26634/data/lessonFlow.ts).
- **R095-B06** — Reordered lesson navigation around explicit problem phases, mapping workshop slugs to stable targets so phase navigation reaches the intended programming problem.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-04-22, [3f8962cc309a:components/LessonFlowDeck.tsx](https://github.com/Kevin-Mok/sliding-window/blob/3f8962cc309a9f113801228f60b4b9fe851ad74a/components/LessonFlowDeck.tsx).

## R096 — Kevin-Mok/spotify-library-intelligence-dashboard

Purpose: Historical Spotify library and listening-history dashboard. Contribution dates: 2018-03-11T00:35:41-05:00 to 2026-02-20T12:57:35-05:00. Technologies: Python, Django, PostgreSQL, JavaScript, D3, django-tables2. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R096-B01** — Separated the Django application into login, API and graph modules, preserving library scanning and authentication through dedicated application URLs and views.
  - Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-06-29, [c949ecd3cc07:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/c949ecd3cc07355a2b3a2a6b575f57560d0ad020/api/views.py).
- **R096-B02** — Stored authenticated user identifiers and secrets in the Django session, making subsequent graph and history requests resolve the current user context.
  - Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-11-06, [3d6dff359d75:login/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/3d6dff359d75346cd4c6351b6a6890f7c5191908/login/views.py).
- **R096-B03** — Implemented listening-history CSV upload handling and server-side import, converting exported play records into database-backed history for the authenticated dashboard workflow.
  - Category: Python + Django. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2018-11-07, [920a9ad7724c:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/920a9ad7724c1c3348a56757c6d4ab2030a14add/api/views.py).
- **R096-B04** — Added incremental listening-history ingestion after the latest stored event, avoiding repeated insertion of older history rows when processing subsequent exported files.
  - Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-11-04, [a399960a4913:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/a399960a49136f48d82d01e846199d297545144d/api/views.py).
- **R096-B05** — Introduced relational history entries connecting users, tracks and play timestamps, allowing the dashboard to retain a structured record of individual listening events.
  - Category: Python + Django. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2018-11-04, [d06e5912cca0:api/models.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/d06e5912cca0c99970552c595c800baa32c647ff/api/models.py).
- **R096-B06** — Added a Django management command for history ingestion, allowing the existing importer to process listening records through a repeatable administrative entry point.
  - Category: Python + Django. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2018-11-17, [4ddf11aa41cb:api/management/commands/update-history.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/4ddf11aa41cb0bde3f5409de62f9693199b65d99/api/management/commands/update-history.py).
- **R096-B07** — Associated uploaded history files with the current Django user, retaining uploader context as history files enter the server-side parsing workflow.
  - Category: Python + Django. Secondary: none. Words: 20.
  - Evidence: Kevin Mok, 2018-11-07, [93e646565a1e:login/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/93e646565a1e34907b36821d53b207dd84c497e1/login/views.py).
- **R096-B08** — Added timestamped history export filenames, allowing successive exported listening-history artifacts to remain distinguishable instead of relying on a single repeated output name.
  - Category: Python + Django. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2018-11-14, [db29bc9f6710:api/views.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/db29bc9f67101295fcdc75d734ff1e42f92dadf5/api/views.py).
- **R096-B09** — Presented stored listening history with django-tables2, selecting relevant columns so timestamped track records can be browsed through a dedicated dashboard page.
  - Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2018-11-06, [29129779928a:graphs/utils.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/29129779928aee62ae0979b1e279e6928b19d596/graphs/utils.py).
- **R096-B10** — Handled duplicate track keys during library ingestion, preserving the existing track relationship rather than failing when a previously stored item reappears.
  - Category: Python + Django. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2019-06-07, [89432834f630:api/utils.py](https://github.com/Kevin-Mok/spotify-library-intelligence-dashboard/blob/89432834f63074b15a5fd0bc324bc0fc5c36f496/api/utils.py).

## R100 — Kevin-Mok/discord-marketplace-bot

Purpose: Discord marketplace listing and purchase workflow. Contribution dates: 2026-01-01T15:18:21-05:00 to 2026-02-20T12:55:33-05:00. Technologies: Python, Red-DiscordBot, discord.py, asyncio, zoneinfo. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 9. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R100-B01** — Implemented explicit marketplace listing state transitions with invalid-transition rejection, keeping listing lifecycle rules separate from Discord command and interaction presentation code.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-03, [f279d528ddb2:cogs/stbmarket/state_machine.py](https://github.com/Kevin-Mok/stb-mkt/blob/f279d528ddb2c55abe6129b4db50484b2e0d3caf/cogs/stbmarket/state_machine.py).
- **R100-B02** — Aggregated listing prices into Discord market boards and refreshed them after listing changes, keeping posted availability summaries aligned with stored listing state.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-05, [41c5595af718:cogs/stbmarket/services/board_manager.py](https://github.com/Kevin-Mok/stb-mkt/blob/41c5595af718b7ca70d8656305808e72ec6c7f90/cogs/stbmarket/services/board_manager.py).
- **R100-B03** — Added asynchronous listing expiry cycles with bounded concurrent processing, transitioning eligible listings and refreshing market boards when scheduled listings become unavailable.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-05, [41c5595af718:cogs/stbmarket/tasks/listing_expiry.py](https://github.com/Kevin-Mok/stb-mkt/blob/41c5595af718b7ca70d8656305808e72ec6c7f90/cogs/stbmarket/tasks/listing_expiry.py).
- **R100-B04** — Connected purchase commands to Discord ticket creation, carrying selected listing details into a dedicated buyer conversation rather than requiring manual ticket setup.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-04, [11a0c40c78c1:cogs/stbmarket/commands/purchase.py](https://github.com/Kevin-Mok/stb-mkt/blob/11a0c40c78c112403322fa85db8be8bc773448e8/cogs/stbmarket/commands/purchase.py).
- **R100-B05** — Implemented recurring market availability windows with IANA timezones and one-time overrides, calculating immutable availability snapshots for staff-facing scheduling and status commands.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-07, [8e100789b49e:cogs/stbmarket/services/availability.py](https://github.com/Kevin-Mok/stb-mkt/blob/8e100789b49e02e22e49257e37d9e4bc66a64528/cogs/stbmarket/services/availability.py).
- **R100-B06** — Added compatibility handling for older Red configuration dictionaries, preventing missing-key lookups from failing when previously saved marketplace settings lack newer fields.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-07, [065e4a219275:cogs/stbmarket/config_compat.py](https://github.com/Kevin-Mok/stb-mkt/blob/065e4a2192758fd8c13d9e1b8d9a530265e96d93/cogs/stbmarket/config_compat.py).
- **R100-B07** — Implemented configurable customer, staff and developer permission tiers, applying command checks and explicit fallbacks when server role mappings have not been configured.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-08, [9b7bb4f493fe:cogs/stbmarket/permissions.py](https://github.com/Kevin-Mok/stb-mkt/blob/9b7bb4f493fe1b609c79d1c5253097ebe82472ff/cogs/stbmarket/permissions.py).
- **R100-B09** — Added a seller price-decrease interaction with lower-price validation, allowing an existing marketplace listing to be updated through a structured Discord workflow.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-01-08, [0b280814f132:cogs/stbmarket/ui/seller_price_decrease.py](https://github.com/Kevin-Mok/stb-mkt/blob/0b280814f13249375d2242e8eb2d0c3d8d0f1c84/cogs/stbmarket/ui/seller_price_decrease.py).
- **R100-B10** — Added fee-proof confirmation notifications for the buyer workflow, routing required payment evidence to the configured user and operations staff for manual review.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-01-08, [6524ee580f7c:cogs/stbmarket/tasks/proof_listener.py](https://github.com/Kevin-Mok/stb-mkt/blob/6524ee580f7c778288c5238817b94d3bffb0bab0/cogs/stbmarket/tasks/proof_listener.py).

## R111 — Kevin-Mok/track-codex-sessions

Purpose: Local Codex session-time and allowance accounting tool. Contribution dates: 2026-10-06T13:51:26-04:00 to 2026-10-29T16:54:58-04:00. Technologies: Python, SQLite, JSONL, unittest, systemd. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R111-B01** — Implemented interval-based work accounting that merges overlapping session spans and subtracts recorded waits, avoiding double-counted elapsed time when concurrent sessions overlap.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-06, [181ea1729b16:src/codex_time/accounting.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/181ea1729b1658ef966dd722fcf95c71920ab991/src/codex_time/accounting.py).
- **R111-B02** — Added incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming appended session records without reparsing every historical rollout during each scan.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/ingest.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/ingest.py).
- **R111-B03** — Introduced partitioned session snapshots and a bounded in-memory session cache, persisting incremental usage observations while rejecting conflicting identities and malformed stored records.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/incremental_storage.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/incremental_storage.py).
- **R111-B04** — Built a content-selecting JSON parser that retains accounting metadata while skipping conversation bodies, allowing usage ingestion without storing full prompt and response text.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/ingest.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/ingest.py).
- **R111-B05** — Added daily repository and session time reports with timezone-aware date allocation, grouping recorded work into directory summaries and individual session contributions.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-08, [316bc3304cbe:src/codex_time/reporting.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/316bc3304cbed6bc175de7cf5dd9dde66d4f26bf/src/codex_time/reporting.py).
- **R111-B06** — Added token usage reports grouped by model, session and directory, separating observed token totals from estimated API-equivalent costs in the resulting summaries.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [625e8247130f:src/codex_time/token_reporting.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/625e8247130f859d3ff7da25549845f9cc06db62/src/codex_time/token_reporting.py).
- **R111-B07** — Cached overview reports against source identity and evidence indexes, allowing unchanged accounting data to reuse previously computed summaries instead of rebuilding them repeatedly.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-10-15, [5d5e937f9cd9:src/codex_time/overview_cache.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/5d5e937f9cd994df83df32db3a8916331e48decb/src/codex_time/overview_cache.py).
- **R111-B08** — Added a reconciliation scheduler for changed and pending session files, preserving unfinished ingestion work across bounded scan cycles and notification-driven background updates.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-14, [33ce9ed0f8f2:src/codex_time/reconciliation.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/33ce9ed0f8f2d792b386a96651a3d4da7550bc2b/src/codex_time/reconciliation.py).
- **R111-B09** — Added visible report-loading progress to the terminal interface, keeping users informed during ingestion and accounting phases that precede the final report output.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-20, [3d8511e3ad7c:src/codex_time/cli.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/3d8511e3ad7c9ff3336798cde5bb69a58c3360f7/src/codex_time/cli.py).
- **R111-B10** — Adjusted allowance reporting to retain observed usage across quota resets, distinguishing recorded work and allowance observations instead of treating resets as lost activity.
  - Category: Developer Tools / Platform Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-10-29, [704c3678cea7:src/codex_time/overview_output.py](https://github.com/Kevin-Mok/track-codex-sessions/blob/704c3678cea747313b91fdaa08666731b9b2e63d/src/codex_time/overview_output.py).

## R116 — Kevin-Mok/python-count

Purpose: Python string-counting practice application. Contribution dates: 2026-07-03T12:03:55-04:00 to 2026-07-03T12:04:58-04:00. Technologies: Next.js, React, TypeScript, JavaScript, Pyodide, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 8. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R116-B01** — Built a string-counting practice interface that progresses from string traversal to manual counters and count shortcuts, keeping runnable examples beside guided explanations.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 22.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:components/ForPracticeApp.tsx](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/components/ForPracticeApp.tsx).
- **R116-B02** — Ran learner Python inside a Pyodide worker with captured standard input and output, keeping browser rendering independent from the student's execution context.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 22.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:public/pyodide-worker.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/public/pyodide-worker.mjs).
- **R116-B03** — Rejected hard-coded answers in manual counting tasks unless code includes the required traversal, retaining the intended learning method in addition to output correctness.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 23.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:lib/practiceChecks.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/lib/practiceChecks.mjs).
- **R116-B04** — Applied task-specific checks for count methods and membership operators, distinguishing manual-loop exercises from later shortcut and rotating-letter capstone problems in validation feedback.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 22.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:lib/practiceChecks.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/lib/practiceChecks.mjs).
- **R116-B05** — Detected common conditional and indentation mistakes and mapped runtime errors to beginner messages, giving learners concrete feedback before or after their Python run.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 23.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:lib/practiceChecks.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/lib/practiceChecks.mjs).
- **R116-B06** — Organized CCC string capstones after manual counting lessons, preserving required sample outputs and providing blank-code quiz variations instead of revealing starter solutions.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 22.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:data/practiceTasks.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/data/practiceTasks.mjs).
- **R116-B07** — Provided separate teacher reference solutions and homework answers, letting instructors review capstone programs without making every solution visible in the primary student workflow.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 23.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:app/teacher-solutions/page.tsx](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/app/teacher-solutions/page.tsx).
- **R116-B08** — Added curriculum tests that enforce manual counting before shortcuts and capstones, catching unintended changes to lesson order, sample outputs and practice coverage.
  - Category: Frontend Engineering. Secondary: Web Development. Words: 22.
  - Evidence: Kevin Mok, 2026-07-03, [e53b10431870:tests/practiceTasks.test.mjs](https://github.com/Kevin-Mok/python-count/blob/e53b10431870dcf6b07434be5f98f9e6af425622/tests/practiceTasks.test.mjs).

## R121 — Kevin-Mok/twitch-following-extension

Purpose: Twitch category Following Chrome extension. Contribution dates: 2026-10-20T19:11:12-04:00 to 2026-10-29T14:40:19-04:00. Technologies: JavaScript, Chrome Extensions, Twitch Helix, OAuth, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R121-B01** — Collected followed live streams through paginated Twitch responses, validating records and rejecting repeated cursors so category filtering does not loop on malformed pagination.
  - Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-20, [dfcdadc02a37:src/core.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/dfcdadc02a37de9d8f1294af663c0c1e2e4ed385/src/core.js).
- **R121-B02** — Filtered followed streams by category, language and tags, producing a focused channel list while retaining the active Twitch directory filter selections.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-20, [dfcdadc02a37:src/core.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/dfcdadc02a37de9d8f1294af663c0c1e2e4ed385/src/core.js).
- **R121-B03** — Integrated a Following option into the Twitch category interface, detecting directory controls and rendering stream cards with validated broadcaster avatars and metadata.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-20, [dfcdadc02a37:src/dom.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/dfcdadc02a37de9d8f1294af663c0c1e2e4ed385/src/dom.js).
- **R121-B04** — Preserved keyboard focus when selecting Following, preventing the injected sort interaction from unexpectedly discarding the focused directory control during selection changes.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-21, [c9d14508af6b:src/content.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/c9d14508af6b1e06d1c3f4fdad7b05bca23570ab/src/content.js).
- **R121-B05** — Validated OAuth callback origin, state and identity scope, rejecting mismatched authorization responses before accepting extension credentials into the authenticated request workflow.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:src/auth.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/src/auth.js).
- **R121-B06** — Restricted credential-management messages to extension setup pages, allowing content scripts to request snapshots without receiving or supplying arbitrary authorization token fields.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:src/auth.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/src/auth.js).
- **R121-B07** — Persisted and renewed Twitch authorization in the extension worker, validating saved account state and refreshing expired credentials before retrieving followed stream data.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-25, [e8fc929d4509:src/background.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/e8fc929d450974f0d765abee81f2cce34c462767/src/background.js).
- **R121-B08** — Remembered Following as the preferred category sort, restoring the chosen mode when navigating between eligible Twitch directory pages through the browser interface.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-21, [a3ac85725ca8:src/content.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/a3ac85725ca864a448c6e2bb7f78d95a586cd5e8/src/content.js).
- **R121-B09** — Added shareable Following URL state and synchronized selected-menu attributes, keeping the injected sort choice visible when navigation updates the active directory route.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-29, [771b2cc137e5:src/content.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/771b2cc137e5c205bf7e38cb47ea8f2faba796da/src/content.js).
- **R121-B10** — Added authorization regression cases for callback mismatches, expired identities and message-sender restrictions, documenting the extension boundary between setup pages and injected content scripts.
  - Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-21, [7d9b1bcb88d4:tests/auth.test.js](https://github.com/Kevin-Mok/twitch-following-extension/blob/7d9b1bcb88d480879cb1eb1ed56a5607c250f0ce/tests/auth.test.js).

## R122 — Kevin-Mok/twitch-grid

Purpose: Twitch multistream browser workspace. Contribution dates: 2026-10-22T14:44:34-04:00 to 2026-10-23T17:44:22-04:00. Technologies: React, TypeScript, Vite, Twitch embeds, Vitest, Playwright. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R122-B01** — Modeled a typed multistream session with channel normalization and explicit limits, rejecting malformed Twitch URLs and duplicate channel entries before updating workspace state.
  - Category: Frontend Engineering. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-10-22, [6ca26a63f90f:src/domain.ts](https://github.com/Kevin-Mok/twitch-grid/blob/6ca26a63f90fc03ca27b107bb50d6a28dfac79a8/src/domain.ts).
- **R122-B02** — Validated persisted workspace data before loading localStorage, returning actionable recovery errors when saved JSON or imported backup structure fails the expected schema.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [6ca26a63f90f:src/storage.ts](https://github.com/Kevin-Mok/twitch-grid/blob/6ca26a63f90fc03ca27b107bb50d6a28dfac79a8/src/storage.ts).
- **R122-B03** — Added profile, backup and share-session data handling with size limits, allowing multistream layouts to be restored or transferred through validated portable state.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [6ca26a63f90f:src/domain.ts](https://github.com/Kevin-Mok/twitch-grid/blob/6ca26a63f90fc03ca27b107bb50d6a28dfac79a8/src/domain.ts).
- **R122-B04** — Calculated video-grid layouts from available viewport dimensions, fitting stream tiles within the workspace while accounting for the surrounding control and chat panels.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [a43169a58058:src/components/PlayerSurface.tsx](https://github.com/Kevin-Mok/twitch-grid/blob/a43169a580581abc0b0ab2ce198469a7203faa2f/src/components/PlayerSurface.tsx).
- **R122-B05** — Applied selected video quality across managed Twitch players, reconciling available quality variants so each embedded stream receives a supported playback preference.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-22, [9fe9e731479d:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/9fe9e731479d1d7326e3209386620531919b6819/src/player/manager.ts).
- **R122-B06** — Constructed Twitch chat embeds with validated parent hosts, allowing selected channel conversations to appear alongside the corresponding video workspace and stream controls.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [6ca26a63f90f:src/chat.ts](https://github.com/Kevin-Mok/twitch-grid/blob/6ca26a63f90fc03ca27b107bb50d6a28dfac79a8/src/chat.ts).
- **R122-B07** — Added labeled frame-rate estimates to player status, distinguishing observed estimates from unavailable playback metadata rather than presenting every status value as authoritative.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [c7e00dc62a82:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/c7e00dc62a829177a13f936d680d8ab070c87b35/src/player/manager.ts); Kevin Mok, 2026-10-22, [c7e00dc62a82:src/components/PlayerSurface.tsx](https://github.com/Kevin-Mok/twitch-grid/blob/c7e00dc62a829177a13f936d680d8ab070c87b35/src/components/PlayerSurface.tsx).
- **R122-B08** — Added bandwidth reporting from player playback statistics, displaying transferred media rate alongside stream status so users can inspect the active viewing workload.
  - Category: Frontend Engineering. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-10-22, [c3d9b38c1620:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/c3d9b38c1620103e15cc43fcb2142310c4712832/src/player/manager.ts).
- **R122-B09** — Prioritized single-stream fullscreen behavior over the multistream grid, allowing a selected player to expand without competing workspace layout controls taking precedence.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-23, [2714a4cd44fe:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/2714a4cd44fe1a5c701ab7429a8224523e84240c/src/player/manager.ts).
- **R122-B10** — Corrected fitted player visibility after viewport layout changes, keeping Twitch video surfaces rendered when the workspace resizes or recalculates stream placement.
  - Category: Frontend Engineering. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-10-23, [de6ce959ff43:src/player/manager.ts](https://github.com/Kevin-Mok/twitch-grid/blob/de6ce959ff43a7d76ccedfeb6e85929e4af679ca/src/player/manager.ts).

## R123 — Kevin-Mok/msg-cap-discord-bot

Purpose: Discord per-guild message-cap and tweet-reader bot. Contribution dates: 2026-10-02T14:01:32-04:00 to 2026-10-22T19:04:19-04:00. Technologies: Python, discord.py, SQLite, asyncio, unittest. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R123-B01** — Implemented per-user Discord message caps with persisted counts and controlled cleanup, retaining a bounded visible message set while recording daily posting totals.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-02, [78a1c0990157:bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/78a1c099015752a9fa656f7d172ec003d56eb914/bot.py).
- **R123-B02** — Isolated channel configuration and cap controllers by Discord guild, preventing one server's monitored channel selection from becoming shared state for other servers.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-02, [339316ade823:guild_bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/339316ade823959096c6af4ef2d67b502ed4f3a9/guild_bot.py).
- **R123-B03** — Validated channel ownership and administrative permissions during server setup, rejecting cross-guild channels or missing bot capabilities before applying a new monitoring configuration.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-02, [339316ade823:guild_bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/339316ade823959096c6af4ef2d67b502ed4f3a9/guild_bot.py).
- **R123-B04** — Added a jump-to-unread interaction backed by selected reader and source state, locating the next eligible tweet without requiring manual channel-history navigation.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-03, [be01d454e4e4:reader_jump.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/be01d454e4e42bc2975392527bb332d13ca231f9/reader_jump.py).
- **R123-B05** — Added restart reconciliation for stored message history, restoring tracking state through bounded asynchronous history scans after the bot process resumes monitoring.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-03, [be01d454e4e4:restart_recovery.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/be01d454e4e42bc2975392527bb332d13ca231f9/restart_recovery.py).
- **R123-B06** — Preserved interrupted reader scans across refresh cycles, continuing unfinished history work instead of discarding progress when a scan exceeds its allotted refresh window.
  - Category: Backend / API Engineering. Secondary: Python. Words: 23.
  - Evidence: Kevin Mok, 2026-10-04, [7dc16711f8b3:reader_jump.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/7dc16711f8b33622947eaf334118bc2c0e8c0283/reader_jump.py).
- **R123-B07** — Cached reader reaction state and separated it from count updates, allowing new-source events to update reader targets without repeatedly rescanning unchanged history.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-06, [5b857ab87519:reader_jump.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/5b857ab8751994cd285625a1001dce926fa2c02d/reader_jump.py).
- **R123-B08** — Preserved original tweet and reply pairs during cap cleanup, selecting linked deletion candidates together rather than leaving mismatched original or summary messages.
  - Category: Backend / API Engineering. Secondary: Python. Words: 22.
  - Evidence: Kevin Mok, 2026-10-13, [d5f67f554a58:bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/d5f67f554a582703276ea764701f0dcc6b1b7ec6/bot.py).
- **R123-B09** — Restricted message counting to configured tweet messages, excluding ordinary source chat from cap totals and restart-recovery accounting in the Discord channel.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-20, [6908a934f56e:guild_bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/6908a934f56e194a7080783d21c602aa6a6eefb3/guild_bot.py).
- **R123-B10** — Preserved newly posted tweets during paired cap cleanup, choosing older eligible pairs for eviction instead of deleting the incoming tweet immediately.
  - Category: Backend / API Engineering. Secondary: Python. Words: 21.
  - Evidence: Kevin Mok, 2026-10-22, [2510257825a0:bot.py](https://github.com/Kevin-Mok/msg-cap-discord-bot/blob/2510257825a0847e41b05151ab289edb51f35d93/bot.py).

## R125 — Kevin-Mok/rekt-by-eth

Purpose: Ethereum wallet gas receipt and historical USD analysis. Contribution dates: 2026-10-29T22:15:17-04:00 to 2026-10-30T03:39:20-04:00. Technologies: JavaScript, BigInt, Ethereum JSON-RPC, Python, node:test. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 9. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R125-B01** — Verified Ethereum gas fees from mainnet transaction receipts, rejecting explorer estimates and wrong-chain responses before including a fee in wallet totals.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-10-30, [12746d4507f4:tests/receipts.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/12746d4507f4cdbc87c4a399526bbe0b3707c2a3/tests/receipts.test.mjs).
- **R125-B02** — Added bounded concurrent receipt retrieval with endpoint backoff, preserving per-transaction verification while allowing healthy RPC endpoints to continue during rate-limited requests.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-10-30, [1efea48174af:tests/receipt-pool.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/1efea48174af036e9f181785a918321a45e4c80b/tests/receipt-pool.test.mjs).
- **R125-B03** — Cached verified receipts within the session, reusing transaction results across wallet analyses and repeated requests instead of retrieving the same receipt again.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 22.
  - Evidence: Kevin Mok, 2026-10-30, [1efea48174af:tests/receipt-pool.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/1efea48174af036e9f181785a918321a45e4c80b/tests/receipt-pool.test.mjs).
- **R125-B04** — Persisted unresolved transaction hashes in resumable checkpoints, retrying missing receipts without refetching completed history pages or duplicating already verified transaction fees.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-10-30, [12746d4507f4:tests/receipts.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/12746d4507f4cdbc87c4a399526bbe0b3707c2a3/tests/receipts.test.mjs).
- **R125-B06** — Exported transaction and wallet totals that reconcile in wei and cents, preserving incomplete-price indicators rather than filling missing historical valuations with zero.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 22.
  - Evidence: Kevin Mok, 2026-10-29, [10e8f4e80d9e:tests/export.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/10e8f4e80d9e93ee215401a418c1715590e8507e/tests/export.test.mjs).
- **R125-B07** — Escaped CSV cells and neutralized spreadsheet formula prefixes, retaining untrusted transaction text without allowing exported labels to become executable spreadsheet formulas.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-10-29, [10e8f4e80d9e:tests/export.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/10e8f4e80d9e93ee215401a418c1715590e8507e/tests/export.test.mjs).
- **R125-B08** — Bucketed transaction fees into UTC months using the same per-row cent values as CSV, keeping chart summaries consistent with exported totals.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 21.
  - Evidence: Kevin Mok, 2026-10-29, [10e8f4e80d9e:tests/export.test.mjs](https://github.com/Kevin-Mok/rekt-by-eth/blob/10e8f4e80d9e93ee215401a418c1715590e8507e/tests/export.test.mjs).
- **R125-B09** — Added a stall watchdog and throttled redraws for wallet analysis, retaining resumable progress when network work stops advancing instead of leaving an indefinite running state.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 25.
  - Evidence: Kevin Mok, 2026-10-30, [33876a2b2bcf:index.html](https://github.com/Kevin-Mok/rekt-by-eth/blob/33876a2b2bcfb925995a748f2358d8c63f6fe497/index.html).
- **R125-B10** — Added retry controls for failed initial network requests, keeping unavailable fee results distinct from verified zero totals in the wallet analysis interface.
  - Category: Web Development. Secondary: Frontend Engineering. Words: 22.
  - Evidence: Kevin Mok, 2026-10-30, [1481608ddb31:index.html](https://github.com/Kevin-Mok/rekt-by-eth/blob/1481608ddb3122163589d971a706182181ecb92a/index.html).

## R127 — Kevin-Mok/toronto-zoo-blog

Purpose: Toronto Zoo field-notes publishing application. Contribution dates: 2026-03-01T10:30:05-05:00 to 2026-03-27T10:56:47-04:00. Technologies: Next.js, TypeScript, Directus, Zod, Prisma, Docker, Whisper. Context/responsibility: Repository contribution; no employment or sole ownership inferred.

Approved candidates: 10. Other locally supported candidates may be withheld; no missing candidates were padded.

- **R127-B01** — Built a typed Directus content provider with validated post mapping, translating CMS media and animal sections into the blog's application-level content model.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [cfbd623cdfcb:lib/directus/queries.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/cfbd623cdfcbca0b84896a437ef95aaf9a2ff8ef/lib/directus/queries.ts).
- **R127-B02** — Implemented canonical date-based blog routes with archive navigation, resolving published posts through structured date segments instead of relying only on flat slug paths.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-01, [164457783e68:app/blog/[...segments]/page.tsx](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/164457783e68efb9356eea9640030e34c0d6c176/app/blog/[...segments]/page.tsx).
- **R127-B03** — Validated contact submissions with Zod and optional database persistence, returning structured API responses while keeping contact handling separate from page-rendering components.
  - Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-01, [f111dc38b0fd:app/api/contact/route.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/f111dc38b0fd34a2908181492709335b91f7afb4/app/api/contact/route.ts).
- **R127-B04** — Added token-protected cache revalidation with validated tag payloads, allowing authorized content refresh requests to invalidate selected Next.js cache entries through an API.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [f111dc38b0fd:app/api/revalidate/route.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/f111dc38b0fd34a2908181492709335b91f7afb4/app/api/revalidate/route.ts).
- **R127-B05** — Generated an RSS feed from the content provider, exposing published blog entries through a standard syndication endpoint alongside the interactive site navigation.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [164457783e68:app/rss.xml/route.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/164457783e68efb9356eea9640030e34c0d6c176/app/rss.xml/route.ts).
- **R127-B06** — Built reusable animal content sections for paired photos and video media, keeping captions, accessibility text and narrative blocks in a shared rendering component.
  - Category: Web Development. Secondary: none. Words: 23.
  - Evidence: Kevin Mok, 2026-03-01, [f111dc38b0fd:components/AnimalSection.tsx](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/f111dc38b0fd34a2908181492709335b91f7afb4/components/AnimalSection.tsx).
- **R127-B07** — Generated route-specific social preview images and metadata, tying blog sharing assets to the canonical post routes used by the publishing application.
  - Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-02, [44af8abac281:app/blog/opengraph-image/[...segments]/route.tsx](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/44af8abac2810c5be0d1a9ce9c86ac1e4ee94d09/app/blog/opengraph-image/[...segments]/route.tsx).
- **R127-B08** — Automated local audio transcription with Whisper and date-based output paths, skipping existing transcripts so repeated media-processing runs preserve previously generated text artifacts.
  - Category: Web Development. Secondary: none. Words: 22.
  - Evidence: Kevin Mok, 2026-03-01, [a101654cda04:scripts/media/transcribe-m4a-to-repo.sh](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/a101654cda0447da0c1ebdc475b940d60caea21c/scripts/media/transcribe-m4a-to-repo.sh).
- **R127-B09** — Added transcript import with paired-audio ordering and content-derived filenames, providing dry-run review before copying dated transcript artifacts into the publishing workspace.
  - Category: Web Development. Secondary: none. Words: 21.
  - Evidence: Kevin Mok, 2026-03-25, [4a6466261cbe:scripts/media/copy-transcripts-to-repo.sh](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/4a6466261cbeec0e5151c30481adfc17aba12c50/scripts/media/copy-transcripts-to-repo.sh).
- **R127-B10** — Added weather summaries to typed post data and blog headers, allowing dated field notes to display a concise environmental context beside each published entry.
  - Category: Web Development. Secondary: none. Words: 24.
  - Evidence: Kevin Mok, 2026-03-02, [2e35aa4e60ac:lib/directus/queries.ts](https://github.com/Kevin-Mok/toronto-zoo-blog/blob/2e35aa4e60ac655e2306f7a147157d55c5083fe2/lib/directus/queries.ts).
````

</reference_document>

## Request

Execute the compiled prompt above using the included reference documents. State missing inputs and access limitations honestly. Do not run local project commands or assume access to files beyond the provided attachments.
