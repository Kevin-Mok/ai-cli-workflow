# Local Skills Catalog

These repo-tracked skills provide reusable Codex workflows. Choose by task below
and open the linked source. This catalog covers `dot_agents/skills/`; external
skills and Codex built-ins have separate install and provenance boundaries.
The approved relevance cull retains `last30days` and merges overlapping planning
and handoff workflows instead of removing their safeguards.

## Instruction Quality And Memory

- [`blood-app`](blood-app/SKILL.md) covers Blood projects, ports, native boundaries and build gates.
- [`cli-output`](cli-output/SKILL.md): Apply emoji hierarchy, aligned labels,
  `--plain`/`--details` and progress to human-facing script and CLI output.
- [`tui`](tui/SKILL.md): Build and verify terminal UIs with OpenTUI from a tested
  starter app.
- [`reusable-script`](reusable-script/SKILL.md): Build scripts with usage/help,
  safe arguments, defaults, dry-run, exit codes, dependency checks and smoke tests.
- [`discord-output`](discord-output/SKILL.md): Shape Discord bot replies,
  webhooks, embeds and alerts with emoji hierarchy, concise scannable lines and
  mention-safe formatting.
- [`discord-msg`](discord-msg/SKILL.md): Turn any input into one short casual Discord message for friends; exact facts, plain markdown, copy-paste only.
- [`gauntlet`](gauntlet/SKILL.md) scores cases and automatically hill climbs. Ask to evaluate only for a read-only scorecard.
- [`skill-audit`](skill-audit/SKILL.md): Audit every skill for token cost and
  real usefulness, then keep, improve, merge or archive it; also the gate for
  adding to AGENTS.md or adding/editing a skill. Replaces `lean-instructions`.
- [`ai-workflow-doctor`](ai-workflow-doctor/SKILL.md): Audit active instruction
  context, references, plan contracts, provenance and skill-catalog drift.
- [`skill-eval`](skill-eval/SKILL.md): Evaluate a named skill with real tasks,
  human-calibrated binary grading and blind comparisons.
- [`feedback-memory`](feedback-memory/SKILL.md): Append durable cross-task user
  preferences to the canonical feedback log.
- [`postmortem-memory-fix`](postmortem-memory-fix/SKILL.md): Retrieve reviewed
  incident remedies, run a registered permanent fix, and keep evidence current.
- [`postmortem-memory`](postmortem-memory/SKILL.md): Legacy alias that resolves
  the old name to `postmortem-memory-fix`.
- [`postmortem-fix`](postmortem-fix/SKILL.md): Short alias that resolves to
  `postmortem-memory-fix`.
- [`personal-context`](personal-context/SKILL.md): Retrieve relevant personal and
  source-backed project briefs. Private records stay outside tracked artifacts.
- [`second-brain-session`](second-brain-session/SKILL.md): Retrieve established
  project/session context and prepare confirmation-gated session closeouts.
- [`context-handoff`](context-handoff/SKILL.md): Maintain a long-task brief,
  observable acceptance criteria, goal, evidence review and progress note; hand
  off strict criterion-by-criterion evidence after interruption or compression.

## Blood House Style

Nine skills capture Kevin's Blood house style beyond layout and gates. Each rule
cites the project file it came from; `blood-app` keeps project layout, manifests
and gates.

- [`blood-cli`](blood-cli/SKILL.md): Own the Blood CLI entry, flags, help text,
  exit codes and stdout/stderr contract.
- [`blood-tui`](blood-tui/SKILL.md): Draw a full-screen Blood terminal frame with
  the `pkg/tui` stack, live keys and the five view states.
- [`blood-gui`](blood-gui/SKILL.md): Build or change a native X11 Blood GUI by
  vendoring `pkg/ui` and carrying each change as a patch.
- [`blood-web`](blood-web/SKILL.md): Build, serve and verify a Blood WebAssembly
  web app or browser game, including the OG card.
- [`blood-publish`](blood-publish/SKILL.md): Publish a Blood project to the
  `blood-stack` org with the Blink audit, the card, the inventory and a changelog.
- [`blood-taste`](blood-taste/SKILL.md): Write Blood names, comments, help,
  README, CHANGELOG and commit text in Kevin's voice.
- [`blood-ux`](blood-ux/SKILL.md): Style any Blood surface from the identity
  tokens and the cross-cutting UX floor; owns `references/tokens.md`.
- [`blood-shot`](blood-shot/SKILL.md): Make a Bloodshot launch trailer or demo
  film, with the Linux install and proof by frame hash.
- [`blood-heroui`](blood-heroui/SKILL.md): Choose and use BloodHeroUI (PoraUI)
  components in a Blood GUI, including the Linux host setup.

## Git And Delivery

Delivery remains best-effort within verified scope. Planning-only requests stay
read-only; unsafe content and unrelated work remain excluded. Matching plans,
tests and documentation accompany the change they describe.

- [`github-vercel`](github-vercel/SKILL.md): Publish a GitHub repository, connect
  it to Vercel and verify automatic production deployments.
- [`commit-plan-push`](commit-plan-push/SKILL.md): Plan dirty work oldest-to-newest.
  Invoking `$commit-plan-push` plans, creates safe coherent commits, then pushes
  once after the full series. Explicit planning-only requests perform no Git writes.
- [`commit-dirty`](commit-dirty/SKILL.md): Verify and ship the authorized dirty
  worktree in a focused commit, reporting failed checks and unsafe residuals.
- [`commit-session`](commit-session/SKILL.md): Make a best-effort commit and upstream push of session changes and minimum reviewed prerequisites; use observed edits when metadata is missing, ship independent safe work when needed, and report blocked candidates.
- [`handoff-sa`](handoff-sa/SKILL.md): Run a git-tracked plan card by card
  through 1214 subagents; the current session monitors and verifies each card.
- [`work-done`](work-done/SKILL.md): Summarize GitHub commits authored by the
  user for a day, week or date range, grouped by repository and outcome, and
  write it to `docs/work-done/<begin>-><end>.md`.
- [`gh-publish`](gh-publish/SKILL.md): Turn a repository into an impressive
  public GitHub launch: README truth, hook, About line, topics, social preview
  and real screenshots, only on explicit request; never an automatic commit or
  push gate.
- [`smoke-test-capture`](smoke-test-capture/SKILL.md): Maintain reusable grouped
  Action/Expected manual checks with the change that creates or alters them.
- [`user-doc`](user-doc/SKILL.md): Write a short feature-specific testing doc
  with workflow-adjacent usage, smoke test, expected output and Markdown viewer steps.
- [`recap`](recap/SKILL.md): Answer "where are we" with status, recent work,
  overarching conversation work, open loops and verified proof commands.

- [`grok-cli-handoff`](grok-cli-handoff/SKILL.md): Verify remote-assistant
  authorization, local checkout evidence and cooperative STOP handling.

## Explicit Task Workflows

- [`coordinated-plan`](coordinated-plan/SKILL.md): Prepare a joint Dot/Firstmate
  plan with checked implementation cards before assigning a Sol executor.
- [`plan`](plan/SKILL.md): Write decision-complete repo plan files with worker
  cards, contracts, RED/GREEN tests and done-checks so 1214 workers can execute
  without deciding.
- [`plan-metaprompt`](plan-metaprompt/SKILL.md): Run `plan` and `metaprompt` in one
  pass: fact-check a pasted plan, write the repo plan and compile its worker prompt.
- [`vocab-suggestions`](vocab-suggestions/SKILL.md): Before a plan or direction is
  confirmed, name the 3 specialist terms that would sharpen it, with example
  usage and a rewritten prompt per term.
- [`img-gen`](img-gen/SKILL.md): Hand Gemini an image job as a context dir of pics,
  plans and prompts.
- [`night`](night/SKILL.md): Run an explicitly requested unattended overnight job
  on a local branch, continue independent work around blockers, and preserve
  manual actions in the private handoff note alongside commit/push checkpoints.
- [`morning`](morning/SKILL.md): Read the night handoff and branch, summarize the
  evidence and every open manual action, and gather choices before acting.
- [`next-tasks`](next-tasks/SKILL.md): Propose a bounded set of verifiable tasks
  from current repository evidence, then execute only the selected task.
- [`fish-alias`](fish-alias/SKILL.md): Add or replace a fish command, directory or
  file shortcut using the established mappings and conflict handling.

## Prompts And Research

- [`metaprompt`](metaprompt/SKILL.md): Create, sharpen or template prompts using
  Sentry's pinned workflow and save the compiled artifact without executing it.
  See the [source and reviewed update record](metaprompt/SOURCE.md).
- [`Metaprompt & Run`](metaprompt-run/SKILL.md) (`$metaprompt-run`): Compile and
  save the request, then start one fresh Codex conversation to execute it within
  the user's existing authorization.
- [`web-handoff`](web-handoff/SKILL.md): When asked "to web ai", hand off
  sanitized current context as a paste-ready web-AI diagnostic prompt with one
  decision question; save it under `docs/`.
- [`last30days`](last30days/SKILL.md): Research recent community and web discussion
  and check source health. Its imported package has a local [source record](last30days/SOURCE.md).
- [`gh-prior-repos`](gh-prior-repos/SKILL.md): Before building a new tool,
  feature or integration, search GitHub repos and code, rank by relevance and
  recency, apply the license rule and extract borrow/avoid guidance.

## Frontend And Browser Work

- [`hallmark`](hallmark/SKILL.md): Explicit-only themed page design with pinned assets and runtime checks; admission PASS.

- [`frontend-design`](frontend-design/SKILL.md): Build frontend web interfaces
  from confirmed audience, use cases and brand context; save agreed missing
  design context in `.impeccable.md` for later sessions. Includes the secondary-text
  inventory and unbriefed comprehension review consolidated from `ai-ux-deslop`.
- [`brand-system-designer`](brand-system-designer/SKILL.md): Develop repo-native
  visual identity, logo, typography, favicon and social asset guidance.
- [`playwright`](playwright/SKILL.md): Automate real browser navigation,
  screenshots, extraction and UI debugging. Load it before Playwright commands.

- [`vercel-react-best-practices`](vercel-react-best-practices/SKILL.md): Explicit
  React/Next.js performance review against pinned Vercel guidance.
- [`shadcn`](shadcn/SKILL.md): Explicit shadcn/ui component, registry and preset
  work; load detailed workflows and rules only when needed.
- [`impeccable`](impeccable/SKILL.md): Pinned explicit web design commands for
  critique, audit, refinement and implementation.
- [`dark-theme`](dark-theme/SKILL.md): GitHub dark palette for every Lavish
  artifact, dashboard, chart and page without an explicit other look.

The pinned local Impeccable replaces its moving external installer; see
[the managed design guide](../../docs/design-skills.md). Codex's
`.system` imagegen and openai-docs skills remain runtime-provided rather than
copied into this catalog. A source cull does not delete installed or upstream
files. Live installation changes and catalog reloads require their own verified
workflow; the trim task performs neither refresh-config nor chezmoi apply.
