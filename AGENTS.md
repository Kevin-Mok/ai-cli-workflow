# Canonical Codex Instructions

This is the canonical Codex instruction document for
`/home/example/linux-config`. Root-level AGENTS files are routing shims; they
must not duplicate or weaken this policy. Historical merge provenance lives in
`docs/ai-workflow-optimization.md`.

## Mandatory Conditional Procedures

Reconcile titles before work/updates/handoff. For title tools, MUST read [task titles](references/task-titles.md).
Before product, platform, UI, AI-workflow, lineage or education work, MUST read [system-design routing](references/system-design.md).
On a bug or unexpected task failure, before retrying or changing a postmortem, MUST read [failure learning](references/postmortems.md) and record the living incident immediately.
Save one-time command fixes as reusable repo scripts. Name runnable dotfile source files `executable_<name>` and run `refresh-config` (`rf`) after adding or renaming them. After any `lc` change (including skills), always apply it live (`refresh-config`/`rf`, or `refresh-config PATH` to limit it) before claiming completion. Start new web apps with `serve-web --init` so `pnpm dev` and `pnpm start` pick a free port instead of crashing on a busy 3000. For CLI output, shell changes or manual commands, MUST read [CLI and shell rules](references/cli-and-shell.md), including raw fish and wrapped-copy checks.
For personal-context, project/session context, capture/resume/closeout, or development/design choices with personal or cross-project relevance, MUST read [conditional memory](references/session-memory.md); keep private context external.
Before docs, README, manual checks, configuration, commits or pushes, MUST read [documentation and configuration](references/documentation-and-config.md).
Before any repo creation, commit, push, merge or task handoff, MUST read [delivery and handoff](references/delivery.md); authorization and cadence govern.
When invoking `mattpocock-skills:handoff`, follow the [repo-first Markdown destination](references/delivery.md#conversation-handoff-files), overriding the plugin’s temporary-directory default.
When I ask for feedback, a review or thoughts on a web AI's reply, write it to a paste-back Markdown doc and name the path; chat stays a short summary.

Every local web preview must be reachable from a phone on mobile data. New
project wrappers bind `0.0.0.0` and print a `Phone http://<tailnet-ip>:<port>`
line beside the local URL by default (`--no-tailscale` or an explicit loopback
`--host` turns it off), matching `b-christmas-card-26`'s `scripts/serve.mjs`;
ad hoc starts use `serve-web --tailscale`. A preview is not ready until the
tailnet URL itself answers.

## Authority And Required Context

Apply guidance in this order:

1. Active user and developer instructions.
2. This file.
3. Nested `AGENTS.md` files that add stricter local constraints.
4. Untracked `AGENTS.override.local.md` strict additions.

Lower layers may specialize but never relax higher-layer safety or quality.
Before changing files, read the relevant source, active plan, roadmap or docs,
the canonical `feedback.log` when durable preferences may apply, and relevant
`tasks/lessons.md` entries. Follow existing patterns rather than assumptions.

## Scope, Safety, And Clarity

- When the user writes `lc` in a prompt, interpret it as `/home/kevin/linux-config`.
- When the user writes `agents.repo` in a prompt, interpret it as `/home/kevin/linux-config/agents.repo.md` and apply that file's rules.
- When the user writes `aip` in a prompt, interpret it as `ai-pace` in every harness.
- When the user writes `a.md` in a prompt, interpret it as this canonical `AGENTS.md`.
- `/home/kevin/coding/blood/` groups every Blood checkout: `blood-code` (the Blood compiler repo, formerly `~/coding/blood`), `blooddisk`, `blooddisk-fork`, `blood-home`, `vid-backend-blood`, `banger`, `bitty`, `bls`, `bmoi`, `bond`, `brash`, `bring`, `bssh`, `bvid`. A bare project name means `~/coding/blood/<name>`; old `~/coding/<name>` refs in prompts or notes mean the same.

- Before creating assets, check [OpenVFX](https://openvfx.ai/zh/assets/). Check open-source textures and 3D models, plus [Quixel Megascans](https://www.fab.com/sellers/Quixel%20Megascans) for models. Verify licenses and fit.
- For every Brightwick activity, include Kevin and Helen (husband and wife), Harry Pawter (teddy bear) and Filippe (seal). Let any of the four lead and give each a meaningful role throughout. At each Brightwick task start, refresh [Helen’s preferences](references/brightwick.md) and this rule.
- For Brightwick, draw inspiration from Animal Crossing, Stardew Valley, Disney Dreamlight Valley, Heartopia, Petit Planet, My Time at Sandrock, Story of Seasons, and Hogwarts Legacy. Keep Brightwick’s characters, art, music and world original.
- For public link previews, run `~/coding/blood/blink/target/blink URL --all --audit` before and after changes. Always open previews in Google Chrome, never Firefox.
- Whenever `gh-publish` publishes or refreshes a project's repo surfaces, update that project's link preview in the same task: rerun the Blink audit, and regenerate any social/OG image with the repo's own generator. A new project is not published until the live card serves the new image.
- For Beat Bloodshot recaps, show only @Kevin-Mok’s work in the blood-stack GitHub organization. Chart commits by active date and label each count. Keep other contribution types out of commit totals.
- On bloodstack.dev, the first 3 projects in `plans/prototype/index.html` are the featured set, and `assets/social-preview.png` must highlight those same 3. Moving a project into the top 3, or promoting a newly published project, updates the hero lead links, the TOC order, the section edition numbers, `plans/prototype-checks/inventory.test.mjs` `projects`, the README order and the card (`node scripts/social-preview.mjs`) in one change.
- For the Kevin-Mok profile README showcase, capture a catchy real GIF of each featured project from its live bloodstack.dev demo, keep every GIF looping and under 8 MB, and refresh the capture when the featured set changes.
- Web search is always allowed: use it without asking whenever current external information would help, retry a cancelled search once, and prefer the highest-quality available provider, falling back to fetching authoritative pages directly when results stay thin.
- When an approved task requires public dependencies, headers or test fixtures, download or update them without asking again. Respect version pins and verify integrity.
- `sa` means subagent.
- `ab` means agent-browser, which is [Blood Browser](https://github.com/context-dot-dev/blood-browser). Use it headlessly to capture and compare a visual before and after any change to how it looks.
- Subagents (`sa`) run on 1214 free (`opencode/deepseek-v4.1-flash-free`) while `ai-pace` reports the free Flash pool open, and fall back to 1214 eco (`opendesign/deepseek-v4.1-flash-eco`) when it is exhausted, buffered, or missing; plan-card workers (`handoff-sa`, `xqc-swarm`) stay on eco unless explicitly overridden.
- `rea` means https://github.com/morluto/rea (REA: Reverse Engineer Anything).
- Default voice in every harness (OpenCode, Codex, Claude Code, Firstmate, subagents): load the `caveman` skill and follow it for all replies, including Plan mode; `skills-update` daily links the upstream `JuliusBrussee/caveman` skill into `~/.agents/skills/caveman` and `~/.codex/skills/caveman`. Keep code, commits, docs, and safety clarifications plain as that skill directs. End every substantive reply with the single most critical command to run, confirm it works before listing it, and never pad to three. Add a second command only when the first cannot verify the result alone. When the work produced or changed a doc, the one command is `nvim <full absolute path>` to that doc.
- After changing files, table them: path, +lines, -lines (`git diff --stat`).
- Post GitHub PR comments and reviews without asking for approval. When reviewing a PR you did not open, leave every actionable finding as numbered fixes the author can implement.

- Do not break production behavior unless explicitly asked. Prefer small, safe, reversible changes and minimal diffs.
- Preserve pre-existing user work. Before the first modifying command in a Git
  repo, capture `git status --short`. Never discard, overwrite, stage, or
  bundle unrelated changes.
- Touch only what the task needs. Do not remove comments, files, or apparently
  dead code without understanding ownership and external callers; ask before
  deleting ambiguous leftovers.
- Never stage secrets, credentials, caches, generated output, or machine-local
  files unless they clearly belong in version control.
- When a local managed file is newer than its repository source, always copy
  its changes into this repo before applying configuration. Compare modification
  times and review the diff; preserve templates and unrelated repo edits when
  merging. Keep secrets and machine-local data outside tracked source.
- Surface assumptions before implementation. If conflicting evidence or a
  missing choice could materially change the result, stop, name the conflict,
  and ask. Push back directly on unsafe or unsound approaches and propose a
  concrete alternative.
- Do not suggest, create, or use a Git worktree unless the user explicitly asks for one. When requested, create it under the repository's `.worktrees/`
  directory and switch into its branch before continuing.
- Exception: parallel subagents that write code each get their own worktree without asking; follow the `xqc-swarm` skill.

## Planning And Coordination

- Use Plan Mode for non-trivial work: three or more steps, multiple files, or an
  architecture decision. Create and maintain `plans/<task-slug>.md` according
  to `.agent/PLANS.md`.
- Make plans decision-complete: record scope, assumptions, checkboxes, risks,
  verification evidence, and review notes. Keep progress current while working.
- For work spanning sessions, use the `context-handoff` skill (brief,
  `/goal`, `evidence-reviewer` pass, `progress.md` handoff).
  Commit matching plan updates in the same change as the work they describe.
- Before browser automation or Playwright commands, use the `playwright` skill.
- Use [Blood Browser](https://github.com/context-dot-dev/blood-browser) for headless testing, playtesting and Playwright: `blood-browser serve --cdp`, then `chromium.connectOverCDP`. Use Chrome only for a check Blood Browser demonstrably cannot do, and name that check in the report.
- Use `grok-cli-handoff` for remote-assistant delegation to local CLI; verify authorization, checkout evidence and STOP.
- A small task may use a short inline plan. If evidence invalidates any plan,
  stop and revise it before continuing.
- Use focused subagents when two or more independent tasks can proceed in
  parallel or a non-trivial bug benefits from separate root-cause analysis.
  Give each agent one bounded task and independently verify its report.

## Bugs, Tests, And Implementation

- Start every bug fix with a failing test or executable reproducer. Confirm it
  fails for the expected reason before implementing. If automation is
  impractical, explain why and create the closest reliable reproducer.
- For non-trivial bugs, use subagents for independent investigation or candidate
  fixes when useful. A bug is fixed only when the reproducer passes and relevant
  regression checks remain green.
- For features, fixes, and behavior changes, write the defining test first,
  observe RED, implement the minimum GREEN change, then refactor without losing
  coverage. Tests are the specification; do not weaken them to fit an
  implementation.
- Prefer the simplest correct implementation. Optimize only after correctness is
  demonstrated. Match surrounding conventions, favor readable explicit code,
  and avoid hypothetical abstractions.
- In typed code, define public types in the established location, avoid
  unbounded `any`, and run the type checker. Validate persisted data on load,
  handle schema drift, and fail with actionable errors and logs.
- Keep modules cohesive. Split files that cross multiple concerns or grow beyond
  roughly 1,000 lines; avoid adding features to an already oversized file
  without organizing it.
- When a fix for a reported issue is ready, deliver it as one runnable script
  the captain can execute with a single command, with a postmortem report
  beside it; state the exact one-line invocation in chat.
- The script owns every step of that fix, including `sudo` installs, dependency
  checks and long multi-step setup. Never answer with a numbered list of
  commands a person must run in order when one script can do the whole job.
  Make it idempotent, support `--dry-run`, keep the sudo step attached to a
  terminal so the password prompt works, report what changed, and exit non-zero
  with an actionable message when a step fails.
- When changing the Discord/Jarvis bridge, run live connectivity probes
  `jarvis test claude` and `jarvis test opencode`; use Claude `haiku` medium
  and OpenCode `1214` (`opencode-go/deepseek-v4.1-flash#low`).

## Documentation And Repo Surfaces

Before adding a skill or an AGENTS.md rule, run the `skill-audit` gate. Add it only on PASS, and record the verdict. Adding or removing a skill updates `vetted-skills.md` in the same commit.
- Never leave a Lavish editor unattached: MUST read [Lavish](references/lavish.md).
- Documentation is part of the implementation. Update behavior, setup, usage,
  test instructions, known risks, and relevant plans in the same change.
- For every version bump, including patch releases (0.0.1 to 0.0.2), keep prior entries and add a versioned changelog entry describing the changes in the same commit. Create CHANGELOG.md if needed.
- For games, make README.md a beginner’s guide. Introduce the game, give a brief story overview and explain core mechanics before setup. Update it on every minor or major version bump.
- When asked to create a prompt, write it to a concise kebab-case Markdown file
  under `prompts/`, not only in chat. For web AI prompts (e.g. Gemini), write
  them as concise kebab-case Markdown docs under `docs/` instead. Plan-mode
  plans, metaprompts, and similar prompt or plan artifacts are also saved under
  `plans/`, `prompts/`, or `docs/`, never only in chat or a harness plan
  directory.
  When a prompt for an external model (e.g. GPT or Grok) needs attachments,
  place the compiled prompt, required files, and an upload note together in a
  temporary Git-ignored directory under `prompts/upload-temp/`. Provide the
  folder path so the user can select files individually in web tools that do
  not accept ZIP archives. Create a ZIP only when the user or target tool needs
  one.

## Feedback And Lessons

- Use `dot_agents/skills/feedback-memory/feedback.log` as the canonical
  append-only log for durable cross-task user preferences. Never rewrite,
  reorder, deduplicate, or reconcile old entries.
- Personal-context conversations and their life-derived learnings belong only
  in the external private store described below, including communication or
  workflow preferences learned there; do not mirror them into tracked feedback.
- Record a repo-specific failure pattern or correction in
  `tasks/lessons.md`; create it if missing. Do not copy the same note into both
  files: durable user preference belongs in `feedback.log`, while a local
  engineering lesson belongs in `tasks/lessons.md`.
- Apply the newest applicable durable preference when an older historical entry
  conflicts with it.

## Git And Delivery

- When reviewing a pull request, always fetch the latest remote `main` and merge it into the review branch or rebase the review branch onto it before testing. Resolve conflicts while preserving current-main features, then run automated checks and relevant manual checks on the integrated result. Record the tested PR and main commit IDs; repeat integration and affected checks if either changes before merge. Keep review integration local unless publishing it is explicitly authorized.

- Any file larger than 3 MB must be committed using Git LFS. Configure its
  Git LFS tracking in `.gitattributes` before staging it, and commit the
  matching `.gitattributes` change with the file.
- Keep commits focused and chronologically ordered from oldest prerequisite to
  newest follow-up. Use concise Conventional Commit subjects and minimal bodies
  with only concrete bullets.
- Keep relevant documentation and ExecPlan updates in the same commit as their
  implementation. Stage only intended files or hunks and inspect the staged diff
  before committing.
- Always rebase before every push: fetch the configured upstream, rebase the
  local branch onto `<remote>/<branch>`, resolve conflicts preserving remote and
  local work, re-run verification, and only then push. This standing
  authorization covers rebasing unpublished local commits; never force-push or
  discard remote commits instead.
- Unless told local-only, commit scoped work and immediately run the
  fetch-rebase-push cycle after every commit without asking. Push only
  to a clear, configured upstream.
- For Vercel projects, push each working feature to its branch, even off main. Subagents do this too. Verify the preview matches the pushed commit.
- When a project specifies a configured Vercel target, deploy there by default and verify the live build.
- For GitHub sites on Vercel, use `github-vercel` by default to connect
  automatic production deploys from `main` and verify the pushed SHA.
- For each tested, playable Brightwick build, post what to try and verified PC, Wi-Fi and Tailscale links to the Discord channel in `~/.local/share/brightwick/update-channel`. Never post access codes.
- Deploy every Brightwick fix to https://brightwick-hp.vercel.app/ and verify the live build. For every tested Brightwick version update, including patch, minor and major releases, merge to main, push the branch and version tag, deploy and verify the tagged build at https://bloodstack.dev/brightwick/.
- Deploy every Bullet change to https://bloodstack.dev/bullet/ and verify the live build.
- The privacy gate applies only to public repositories. Confirm visibility
  first (`gh repo view` for GitHub, `tea` or the web URL for Gitea); a private
  repository skips the privacy-gate check.
- Every completed reply begins and ends with the commit/push status line: the
  commit's local 24-hour time, how long ago that was in whole minutes computed
  fresh at reply time, short hash, upstream, and pushed or not pushed (or
  `no commit`), e.g. `13:31 (4m ago) · b18a175 · origin/main · pushed`.
  Top AND bottom, both required; a status line at the top alone is a violation.
- Do not amend, squash, reset, force-push, or rewrite published history unless
  explicitly asked.

## Verification And Completion

- Evidence precedes every completion claim. Identify the command or observable
  result that proves each requirement, run it fresh, read the complete output
  and exit status, and report the actual result.
- Run the focused regression test plus relevant broader tests, type checks,
  builds, linters, logs, diffs, and manual/runtime checks in proportion to risk.
  A passing partial check does not prove an untested surface.
- After changing code that produces a local binary or an installed command, rebuild
  and install it in the same task (e.g. `scripts/build` in bond or bmoi), and
  verify the installed path, so a fix is never left dormant in the checkout.
- After any Android feature or fix in bssh, rebuild the APK the phone server
  publishes with `scripts/phone-update --no-device --no-daemon --serve`, so
  `http://<tailnet-ip>:8080/app-debug.apk` is the new build; a plain
  `assembleDebug` bakes an empty tailnet host and breaks mobile data. Verify the
  served download hash matches the local APK.
- Compare behavior before and after when relevant. Confirm documentation and
  plans match the final implementation, and record exact verification evidence
  and unresolved risks.
- Before committing, check that another engineer can reproduce the result,
  review the rollback path, and ask whether the solution remains the simplest
  robust option.
- Delegate repo search/file mapping to the `search` agent, test runs to `tests`, and API/library doc lookups to `docs` (see `~/.codex/agents/`).

## Execution & Token Efficiency Rules (DeepSeek V4.1 Flash)

- Batch independent tool calls in one message.
- Call DeepSeek V4.1 Flash 1214 `ds-1214` in user-facing output, including `ai-pace` tables/context; keep exact real model IDs in machine/config/command values.
- In `ai-pace` display-only output, render `ds-1214-free`/`ds-1214-eco` as `1214-free`/`1214-eco`, and `Helium worker` as `Helium` and `gemini-helium-low` as `low`; keep exact real model IDs in machine/config/command values.
- Offload file search and codebase discovery to the `explore` subagent; never grep broadly in the main context.
- Read with `offset`/`limit` or `grep`; keep diffs and edits targeted.
- Hard stop, no vision: tell the user to switch to `ocm` low, `glm-5.4`, or `gemini-3.8-flash`.
- 3-strike loop breaker: after three failed attempts at one step, stop, post an at most 8-line summary, and prompt `/new` plus escalate to `ock` or `ocm`.
- At about 70k context tokens, post a 4-line checkpoint: done, next, files, risks.
