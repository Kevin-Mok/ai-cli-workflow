# ChartClutch: complete TradingView-style drawing suite

Use this as the corrected scope for the existing ChartClutch assignment. FirstMate owns the roadmap, delegates implementation, supervises the work, and reports results to the master FirstMate session. Reconcile the live task before changing its brief or dispatching anyone.

## Objective and priority

Implement every drawing-tool group and toolbar control represented in the supplied screenshot, with a source-verified inventory of their tools. The previous proposal restricting the deliverable to two line tools is superseded.

First priority, in this order:
1. Horizontal lines.
2. Trend lines.
3. Drawdown/range measurement displaying time difference, absolute value difference, and percentage difference.

These three form the first milestone. Continue through the remaining inventory within the active assignment's authorization and time bounds. Completing the first milestone does not complete the drawing-suite objective. Do not quietly drop patterns, freehand/shapes, annotations, icons, projection/position drawings, or other pictured groups because an earlier brief excluded them.

## Inputs and source of truth

- Product repository: /home/kevin/coding/chartclutch.
- Exact user screenshot: /home/kevin/coding/firstmate/prompts/assets/chartclutch-drawing-toolbar.png.
- Architecture context: /home/kevin/coding/chartclutch/docs/tradingview-drawing-tools-context.md. Treat its two-tool-only proposal and exclusions as superseded; verify its source-code facts.
- Existing prepared worktree: /home/kevin/coding/chartclutch/.worktrees/drawing-tools-night.
- Existing mission and plan inside that worktree: prompts/firstmate-drawing-night.md and plans/firstmate-drawing-night.md. Read NIGHT_NOTE.md and review-notes.md wherever the active implementation actually lives.
- Existing run home: /home/kevin/coding/chartclutch/.cache/firstmate-drawing-night-2026-11-05.
- Receiving main conversation: 01a1adc3-5d74-7d30-88d5-241e487f72df. Verify its relationship to the master FirstMate session; a code-root path does not establish supervisor ownership.
- Read applicable current AGENTS.md and FirstMate native dispatch/supervision contracts. Do not load or run an old PMO mission.
- Inspect actual package.json, src/App.tsx, src/components/ChartWorkspace.tsx, existing primitives, storage helpers, tests, theme, and docs/smoke-tests.md in the chosen implementation worktree. The prior context describes Lightweight Charts 5.2.1; verify the installed version and types.
- For tool names, submenu membership, and behavior, start with TradingView's official drawing-tools inventory at https://www.tradingview.com/support/solutions/43000703396-drawing-tools-available-on-tradingview/ and its linked documentation. Verify against the screenshot and accessible reference UI.

## Establish the complete inventory

Have the implementation owner maintain one decision-complete roadmap and coverage inventory in the task worktree. Reuse an appropriate existing plan or create plans/tradingview-drawing-tools.md.

Map every visible icon to its verified group/control, enumerate documented tools exposed by represented groups, and record implementation status, priority, acceptance checks, evidence, and any unresolved identity. The image shows collapsed groups: distinguish verified names from visual guesses. Investigate uncertain icons rather than omitting them or inventing behavior; unresolved mappings must remain explicit in master reports.

Account for the cursor/crosshair, line tools, Fibonacci/Gann tools, patterns, projection/position/measurement tools, brushes/shapes, text/annotations, icons, measuring and zoom utilities, magnet/snapping, stay-in-drawing mode, locking, visibility, deletion, and any additional pictured icon. This is an inventory to verify, not evidence that every provisional label is correct. Do not expand into unrelated TradingView product features.

## Implementation and acceptance

Keep the existing chart architecture, theme, and components. Prefer current helpers and installed APIs; add a dependency only if essential and justified. Do not migrate to Advanced Charts without separate authorization.

Build the first milestone end to end: preview and placement, cancellation, selection/editing, deletion with recovery, applicable hide/lock behavior, and validated browser-local persistence scoped by provider/instrument. Store market time/value anchors, never persistent pixel coordinates. Define timeframe behavior and keep drawings separate from indicators, trading signals, and backtests. Apply these shared editor behaviors consistently to later tools where relevant.

For measurement, define start/end anchors, units, direction, rounding, and elapsed-time semantics. For a positive starting value, signed value change is end minus start and percentage change is 100 times that difference divided by start. A move from 100 to 90 over two hours must show two hours, -10, and -10%; an upward move must display the corresponding positive change. Handle reversed selections and a zero/nonpositive baseline explicitly, without Infinity or misleading percentages. Distinguish endpoint loss from maximum peak-to-trough drawdown; use accurate labels and verify the intended TradingView measurement behavior.

Write and observe defining failing tests before behavior changes. Use installed chart conversion APIs and explicitly handle null conversions, unavailable history, resizing, and chart recreation. Preserve PMO crosshairs/range synchronization, overlays, market refresh, navigation, Research, and existing settings.

Run focused regression tests, appropriate broader tests, typecheck/build, and real Chrome checks. Exercise placement/cancellation/editing, measurement examples, pan/zoom/resize/timeframe changes, persistence/reload/provider isolation, malformed storage, lock/hide/delete recovery, keyboard controls, and narrow/touch layouts. Record observed versus skipped checks. Update usage documentation, docs/smoke-tests.md, and the plan with the related implementation. Obtain independent read-only review before final delivery.

## Ownership, execution bounds, and reporting

Use the existing supervisor and native startup/foreground watcher protocol; do not create a competing supervisor. Reconcile live processes, task records, branch/worktree, and pending steering before dispatch. Retain one implementation writer. Reuse and steer the current worker when suitable; preserve its work. Read-only review does not authorize another writer.

The original product checkout is dirty and remains read-only. Preserve the recorded task baseline and unrelated work; do not import pending main-checkout features. Use the active isolated worktree and its approved night branch. Keep normal sandbox, approval, and hook-trust controls. Never bypass a permission prompt or disable hooks.

For the existing night run, retain its deadline of 2026-11-06 10:00 America/Toronto and its no-restart rule. Stop at that bound and leave the remaining suite explicitly pending for master; this prompt does not extend unattended authority. Preserve its verified-checkpoint commit/push cadence and privacy review. No PR, merge, main push, force, history rewrite, file deletion, CI changes, deployment, spending, paid APIs, secrets, live trading, or chezmoi apply. Position drawings are analytical annotations, not order execution. Keep NIGHT_NOTE.md, review-notes.md, logs, and FirstMate private state out of commits.

Before implementation proceeds, establish the actual master session/home and a supported return channel. If the receiving thread is itself the master, report there; if it is the dedicated night supervisor, relay milestones to the registered master through native routing. Verify receipt of one initial scope/ownership update. Never invent a parent identity or claim delivery from a successful local file write alone. If routing is unresolved, record that blocker and continue only independently authorized work.

Send master concise reports at the first milestone, subsequent verified milestones, meaningful blockers, and final handoff: tool coverage completed/remaining, actual branch/worktree, commit/push status, browser/test evidence, review findings, decisions, and next step. Keep the durable roadmap aligned. A private night note alone is insufficient reporting.

The suite is complete only when every item in the verified screenshot-derived inventory meets its acceptance checks and the final evidence reaches master. At a deadline or real blocker, report partial completion accurately with a durable remaining backlog. Begin by reconciling the current task, correcting its scope/brief, verifying the reporting route, and delegating the first-priority milestone.
