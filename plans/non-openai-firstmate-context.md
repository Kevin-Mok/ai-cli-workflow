# Firstmate Research Context

This dossier gives Gemini only the context needed to compare non-OpenAI agent workflows for Firstmate. It distinguishes local source evidence, historical workflow signals, run-specific controls, and claims that still need current official verification.

## Goal

Evaluate a setup where Firstmate remains the local coordinator, a separate high-reasoning agent reviews evidence and gives it direction, and lower-cost workers carry out approved tasks. The design must support useful overnight work while enforcing a real spending limit and a per-run deadline outside the model's own instructions.

This is research only. No account, model, permission, billing, or Firstmate configuration change is approved by this dossier.

## Current Firstmate source snapshot

The inspected Firstmate checkout was at commit `5a879390f0c9cc01caf354d15781e995ff206722`. The cited files below were clean at that snapshot; unrelated paths in the checkout were dirty. These are local project facts, not current vendor pricing or a guarantee that the latest upstream release behaves the same way.

| Finding | Evidence in the inspected checkout | Limit |
| --- | --- | --- |
| Firstmate supports several primary harnesses. Claude Code, Grok, and Pi are equal co-primary recommendations; Codex and OpenCode are also verified primaries, along with other listed options. | `README.md:63-80` | Do not narrow the system to only OpenCode and Claude. This user's selected Firstmate setup is separately documented in `ai-cli-workflow/docs/firstmate.md`. |
| Claude Code has a documented primary supervision protocol. | `docs/supervision-protocols/claude.md` | Verify current official Claude Code plan, model, hook, and quota details independently. |
| OpenCode has a documented persistent-TUI primary protocol. | `docs/supervision-protocols/opencode.md` | The protocol explicitly targets the persistent TUI, not headless `opencode run`. It does not establish model credits. |
| Gemini CLI has a verified crewmate adapter in the local evidence. | `docs/verification/runtime-backends.md:1015-1218` | The evidence is version/date scoped. The same file says Gemini as a primary or secondmate is unverified and refused by the local spawn path. |
| Antigravity CLI is recognized as `agy` and supported on the crew/scout path. | `bin/fm-spawn.sh:2522-2536,2615-2657` and `bin/fm-agent-process-lib.sh:47-53` | The local source says `agy` lacks primary supervision and is refused as a secondmate. Process detection alone is not proof of full lifecycle support. |
| “Fable” appears in a Firstmate Devin model label. | `docs/verification/devin.md:53-76` | This does not identify the user's intended “Fable” product or prove it is a standalone provider. Resolve by exact current official name. |
| No current tracked source was located for “T3” or an OpenCode/DeepSeek credit entitlement. | Targeted search of Firstmate tracked docs/source during this task | Treat both as unanswered research questions. Do not count credits without an official source and applicable plan terms. |

The local Firstmate guide in this repository still describes Kevin's selected Codex-native setup. The new research request reopens the provider choice for comparison only; it does not change the live setup or the older durable preference on its own.

## Transcript evidence and scope

The ZIP contains the three full Dot transcript files named in the approved plan. They are historical records, not current policy or authoritative telemetry. Read only the workflow-relevant portions below and do not reproduce unrelated personal or job-search details.

| Source excerpt | Useful signal | Classification |
| --- | --- | --- |
| `transcript.md:1-4` | Earlier workflow language placed direction and limits with the user, coordination with Firstmate, and implementation with workers; it also stated a Codex default. | Historical standing preference, explicitly reopened for evaluation by this task. No provider switch or login is authorized. |
| `transcript.md:7` | A high-reasoning planning pass was requested to produce implementation detail for a lower-cost worker in one bounded run. | Relevant design signal; the quota percentage and 7 p.m.–10 a.m. schedule on this line belong only to that run. |
| `transcript-2.md:1` | One run used a tightly bounded private task card with path, privacy, evidence, and stop conditions. | Example of task-scoped controls, not a universal workflow or permission grant. Ignore the job/resume specifics. |
| `t-3.md:164-181` | A planning discussion separates durable inference, host-side pacing/cutoff, and independent feedback; it proposes measurable queue-continuation checks and lists what was unproven. | Useful hypothesis and acceptance-test pattern. Its résumé workload, 70% quota target, and 10 a.m. Toronto cutoff are run-specific. |

The transcripts do not prove that persistent reasoning keeps a host alive, that a queue replenishes itself reliably, that a model enforces spend, or that an overnight run completed safely. Require independent host/runtime evidence for each claim.

## Research constraints

- The target design must exclude OpenAI models and APIs. OpenAI may appear only as a value comparator, never as a target component.
- Keep Firstmate as the sole local coordinator. The reviewer should send evidence-backed, bounded guidance to Firstmate; it should not create a competing coordinator or gain unapproved write, merge, push, restart, or purchase authority.
- Compare subscription plans and API billing separately. Show the full recurring cost in CAD, with the source currency, FX date/rate, tax treatment, quotas, included credits, and overage assumptions.
- Budget bands are $100 CAD/month target, $150 acceptable, and $200 stretch ceiling. Treat promotional credits as zero in the baseline; show them only as a separately dated sensitivity case.
- Evaluate privacy/data retention and whether source code, prompts, and transcripts leave the machine. Recommend minimizing shared context; do not send the full Dot transcripts to any additional service.
- Treat user-confirmation points, explicit human holds, spend ceilings, and per-run deadlines as host-enforced controls. Model instructions alone do not satisfy them.
- The latest official sources must define model and CLI availability, regional restrictions, usage caps, privacy terms, and pricing. Include publication/update date and access date for each citation.

## Unknowns Gemini must resolve

1. What exact current products or model names are meant by “T3” and “Fable”? If evidence does not uniquely resolve either, leave it unresolved and state what clarification is needed.
2. Does any official OpenCode or model-provider plan currently include DeepSeek usage credits? Identify who grants the credit, eligible models, limits, expiry, region, and overage. If the source is not official or the entitlement cannot be verified, value it at zero.
3. Which supported Firstmate primary can run the proposed non-OpenAI coordinator reliably, and which options are worker-only? Distinguish tested local support from vendor availability.
4. Which provider offers a truly separate reviewer with enough context and reasoning, and how can Firstmate receive structured, source-grounded direction without concurrent writers?
5. Which mechanisms enforce the $200 monthly ceiling and each run's stop time even if the model hangs, the queue is empty, or supervision loses its heartbeat?

## Desired decision

Recommend a staged pilot, not an immediate switch. The pilot should name one primary host, one independent reviewer, one low-cost worker route, a read-only evidence path, an external budget guard, an external deadline/stop check, and rollback conditions. It must include measurable acceptance checks for review quality, queue replenishment, Firstmate compatibility, no duplicate writers, and stopping at the budget or deadline.
