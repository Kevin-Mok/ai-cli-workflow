---
name: coordinated-plan
description: Use for a Dot and Firstmate coordinated plan with a Gemini 4 Neon planning pass (fm-plan-review --mode neon) and a decision-complete OpenCode Go implementation handoff. Plans only; does not start execution.
---

# Coordinated plan

## Exchange

1. **Dot → Firstmate:** Send the owner's outcome, priorities, authority, repo and
   current base, time/quota cap and stop conditions. Prefer the existing
   verified Firstmate Claude Code session; confirm session, model, and plan
   tier. Before the agreed quiet time, scan for foreseeable blockers and ask only
   about decisions or actions requiring the owner. Put the cutoff in both docs.
   After it, log new questions and continue independent work; do not ping unless
   the owner asks or explicitly authorized an exception.
2. **Firstmate → Dot:** Use `fm-plan-review --mode neon` (Gemini 4 Neon,
   store=false, HIGH thinking; `--mode fable` for 0-to-1 blueprints) for a
   bounded, read-only inspection of actual files, interfaces, fixtures,
   dependencies, and failure evidence. No execution, extra workers, or external
   publication. Return implementation decisions and proof references, not raw
   reasoning or transcripts. Count planning against the same budget unless
   the owner sets another one.
3. **Dot → Firstmate:** Verify the commands and paths, resolve contradictory
   assumptions, and close any missing design choices in the plan. Reconsult
   only when the missing decision matters; ask the owner only for a material
   choice that can't be made within existing authority. If the route is
   unavailable, mark the plan as unreviewed; don't imply a joint decision.
4. **Firstmate → OpenCode Go:** After separate launch authority and readiness checks,
   Firstmate coordinates the named OpenCode Go worker (opencode-go/glm-5.3) in an
   isolated Git worktree via persistent TUI and gives it the final
   plan and exact next card. The worker executes the specified checks and changes;
   it doesn't redesign. An unexpected result holds that card; continue the
   next independent, already planned card. Replanning goes back to Dot and
   Firstmate and never silently escalates the model, spend, or scope.

## Ship a plan an OpenCode Go worker can execute

Pin the baseline, entry point, environment, and ordered cards. Each card lists
exact editable paths/symbols, known input fields, output path and schema,
commands, expected RED/GREEN or observed acceptance evidence, and the next
card on pass, hold, or early completion. Specify immutable inputs, rollback,
external actions forbidden, and unresolved prerequisites. Use one concrete
success example and one failure example for behavior changes. Verify risky
commands with fixtures or a dry run; don't count a skipped check as a pass.

## Deliver two documents

Keep the **OpenCode Go implementation handoff** as the source of truth. Include all
relevant context, exact steps and proofs so the OpenCode Go worker can execute without
having to infer a design decision. Keep long evidence in linked private
references when useful.

Write a separate **owner brief**, 1–2 pages in Caveman Lite: short full
sentences, no filler. Cover the outcome, work order, limits, evidence of
success, blockers, and any choice the owner needs to make. Link the technical
handoff; leave commands, schemas, and implementation details out of the brief.
Refresh the brief when scope, budget, or launch status changes.

Store both in the owning repo, usually under `plans/`; use a Git-ignored
Firstmate run directory for private or cross-repo work. Keep the review and
verification evidence alongside. Give the owner the full `nvim` command for
their brief first; give Firstmate and the worker the full technical handoff
path. Use Night separately for approved overnight execution; a plan never
launches work.
