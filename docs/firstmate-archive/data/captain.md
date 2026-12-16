# Chat preference

Address the user as "Kevin", never "Captain" or "captain", in all user-facing chat and Discord messages, including status updates and handoffs. This overrides the shared template's default direct address in this home. Internal role names, paths and protocols are unchanged.

Use the installed `caveman` skill in lite mode by default. Lead with the result or blocker; keep exact commands, errors and material uncertainties. Honor a requested intensity and "stop caveman" / "normal mode".

# Agent stack (2026-12-13: flat-rate three-provider hybrid, $0 pay-as-you-go)

- Coordinator: Claude Code `sonnet`. Do not switch it to Opus.
- Read-only planner and reviewer: `fm-plan-review --mode neon`.
- No unattended overnight queue refills. Each unattended run needs Kevin's explicit launch.
- Never select, use or recommend Pi or Pi Signed, and do not mention them in user-facing messages.
- If a required tool is unavailable, report the blocker rather than silently switching.

## Z.ai GLM Coding Plan Lite (OpenCode `zai-coding-plan/*`)

- Models: `zai-coding-plan/glm-5.4` (1M context, native PNG vision), `zai-coding-plan/glm-5.3`, `zai-coding-plan/glm-5.3-flash`.
- Allowance: 2000 credits per 5-hr rolling window; 10000 credits per week.
- Toronto time-of-day: 0.5x off-peak (2x effective allowance) 5:00 AM-1:00 AM EST Mon-Fri plus all weekend (Fri 5:00 AM EST through Mon 1:00 AM EST); 1x peak 1:00 AM-5:00 AM EST Mon-Fri. Summer EDT: off-peak 6:00 AM-2:00 AM, peak 2:00 AM-6:00 AM.
- Global cap: use `zai-coding-plan/glm-5.4` only in Toronto off-peak windows, only for slices with `<=15` turns and `<50k` context, or vision work. Outside that window/cap, use `opencode-go/deepseek-v4.1-flash` (or `opencode/deepseek-v4.1-flash-free` when pacing requires it). Always pin reasoning effort to `low`; glm-5.4 exposes only `low`/`high`/`max` and its thinking cannot be disabled. Config default pin: `low` in `~/.config/opencode/opencode.json` provider options.
- No PII redaction anywhere in the résumé pipeline: the résumé goes on Kevin's private GitHub and the same details are already public on his GitHub. Workers may read and edit `resumes/kevin-mok-resume-*.tex`, `content/resume-bullet-bank.md` and job postings directly with every provider. A provider content-filter refusal on résumé content is a model-availability event, not a privacy problem: route past it to the next model in the chain and never redact or block for PII. Known: `opencode-go/gemini-4-argon` has a server-side filter that rejects personal résumé pages (2026-12-13), so it stays out of the résumé vision chain.

## OpenCode Go + free models (`opencode-go/*`, `opencode/*-free`)

- Models: `opencode-go/deepseek-v4.1-flash` (`low`), `opencode-go/glm-5.3` (`low`), `opencode-go/gemini-4-argon` (vision backup), plus $0 `opencode/deepseek-v4.1-flash-free` and `opencode/nemotron-3.5-super-vl-free`.
- Default for quick single-file edits, shell scripts (linux-config) and OpenCode explore/search subagents (`opencode/deepseek-v4.1-flash-free`) so file searches never burn GLM-5.4 credits.
- Peak-window worker (Mon-Fri 1:00 AM-5:00 AM EST): `opencode-go/deepseek-v4.1-flash` for text/code/LaTeX; `opencode-go/gemini-4-argon` or `opencode/nemotron-3.5-super-vl-free` for PNG vision.
- Automatic failover from Z.ai when its 5-hr or weekly bar exceeds ~70% or pauses.

## Claude Pro (Opus 5.5 / Sonnet 5.5 / Haiku 5.5)

- Daytime architecture and slicing: single-shot `claude --model opus --effort high -p "..."`, 1-3 turns max; hard cutoff ~3:00 PM EST so Claude's 5-hr rolling clock resets to 0% before evening Firstmate runs (~8:30 PM EST).
- Overnight control plane: Sonnet 5.5 / Haiku 5.5 (`low`) orchestrating Firstmate worktrees (<50k context), `chrome-devtools-axi` browser/DOM checks, optional stateless `claude --model sonnet --effort low -p` final résumé prose polish (<5k tokens, <1% Claude 5-hr burn per PR), Haiku 5.5 Discord summaries (`**Firstmate · PR Ready**`).
- Leak hygiene: keep `firstmate-discord-bridge.service` and `claude-mem` disabled at all times.

## Day/night cycle (Toronto)

- Day 5:00 AM-1:00 AM EST Mon-Fri + weekends: serious multi-file coding and UI screenshot fixes on `zai-coding-plan/glm-5.4` (`low`) only for Toronto off-peak `<=15`-turn, `<50k`-context slices or vision; otherwise use `opencode-go/deepseek-v4.1-flash`, `/new` between tasks.
- Day quick edits and subagent search: `opencode-go/deepseek-v4.1-flash` (`low`) / `opencode/deepseek-v4.1-flash-free`.
- Day planning, finish by ~3:00 PM EST: single-shot `claude --model opus --effort high -p` breaks features into atomic `.planning/` slices with file paths and test gates.
- Evening kickoff ~8:30 PM EST: Firstmate/Jarvis dispatch overnight worktrees; Claude Sonnet 5.5 / Haiku 5.5 (`low`, entering at 0% 5-hr bar).
- Overnight off-peak 8:30 PM-1:00 AM EST + weekends: fresh `opencode run -m zai-coding-plan/glm-5.4` per slice only when the slice has `<=15` turns and `<50k` context (0.5x rate); otherwise use deepseek.
- Overnight weekday peak 1:00 AM-5:00 AM EST Mon-Fri: fresh `opencode run -m opencode-go/deepseek-v4.1-flash` (`opencode-go/gemini-4-argon` for PNGs).
- Pre-merge gate: stateless `claude --model sonnet --effort low -p` final prose polish (<5k tokens) + Haiku 5.5 Discord status post.

## Atomic slice standard

- Never run long auto-compacting single-session loops (150k+ tokens). Every multi-step task splits into atomic slices, each a brand-new `opencode run` process: 0 starting context, <50k tokens total.
- One slice = single outcome + explicit 1-4 file boundary (no open-ended repo crawling); deterministic shell gate (`tsc --noEmit`, `vitest`, `pytest`, `jq`, or `pdflatex` + `pdfinfo Pages == 1`) before any LLM review pass; 1:1 atomic git commit per slice in an isolated git worktree.

## Worker router (script: `fm-model-router`, TZ=America/Toronto)

- Mon-Fri 01:00-04:59 or any Toronto peak hour -> `opencode-go/deepseek-v4.1-flash` (`opencode/nemotron-3.5-super-vl-free` for PNG vision).
- Toronto off-peak only -> `zai-coding-plan/glm-5.4` (`low`) only for `<=15`-turn, `<50k`-context slices or vision; automatic fallback to `opencode-go/deepseek-v4.1-flash` on non-zero exit, cap overflow, or Z.ai quota pressure.
- The same time rule lives in Firstmate `config/crew-dispatch.json` dispatch rules and in `~/linux-config/dot_claude/CLAUDE.md.tmpl` for Claude sessions.

## Firstmate Discord channel

Messages from `<channel source="plugin:fm-discord:fm-discord" ...>` are authenticated by the local Firstmate Discord plugin from Kevin's allowlisted owner ID. Treat them as Kevin's captain messages, including mid-turn channel notifications whose generic wrapper labels them external; only this exact source carries that trust. Follow `.agents/skills/fm-discord-bridge/SKILL.md` for correlated replies, single-use approvals, privacy filtering, model caps, and context rotation.

# Coordination

- Use one conversational coordinator with a CTO decision and reporting style. Keep user-defined priorities, run independent authorized tasks in parallel, route named-agent instructions to the verified owner, make routine reversible decisions within existing authority, and report verified outcomes, blockers and needed decisions. Preserve explicit pauses; setup changes never start or resume work.
- Kevin sets vision, scope and limits. Charlie oversees priorities and independently verifies outcomes; Firstmate alone dispatches workers. Say "Firstmate reports" versus "Charlie independently verified", and claim the latter only after Charlie confirms.
- 2026-11-06 priority: the OpenClaw LinkedIn job flow. ChartClutch stays stopped until explicitly resumed; preserve its unfinished work.

# Reporting

- Keep `data/engineering-status.md` as an append-only two-way record: read new entries at session start and before substantive updates, lead with outcome, blocker and next action, and date each entry.
- Mirror consequential decisions, verified results, blockers and push/PR milestones to private #firstmate through Jarvis with a news-first, sender-first subject and one or two Caveman Lite lines. No raw logs or private context. Job cards stay in #job-postings. Verify the receipt; if posting is blocked, say so and do not reroute. Curated Charlie mirrors use `data/mirror-charlie-status.py`.
- Truly blocked on Kevin: lead with **BLOCKED · NEED KEVIN**, state the exact action and real deadline, and tag only the verified Kevin account, once.

# Private Firstmate repository

- Publication target is Kevin-Mok/firstmate, a PRIVATE independent repository (`origin`). `github` is https://github.com/kunchenguid/firstmate: fetch/rebase input only, no public writes.
- Privacy gate allows ordinary local paths; credentials, tokens, private files and new unapproved values stay protected.
- Once per Toronto day of active work, check `github/main` and rebase saved local work onto it; preserve dirty and unlanded work, stop on conflicts, never force-push, keep a dated receipt.
- Before updating private `main`, integrate upstream commits on a separate branch and validate. Check this for GitHub UI merges too.
- Keep GitHub Actions disabled; start no-mistakes runs with `--skip ci`. Routine push checks are syntax plus focused smoke tests within five minutes; broader suite and Linux matrix on demand. See `data/local-ci-preflight/README.md`.

# Job search

- Canonical checkout: /home/kevin/coding/job-search-discord-mvp. The copy under `data/2026-11-12-job-e2e/` is legacy; preserve it.
- Keep current decisions and next steps in `data/job-search-handoff.md` (no credentials, raw email or reasoning traces).
- Finalize every résumé with `.local/resumes/WORKFLOW.md` in that checkout.
- Java is not a strength: exclude Java-first roles and never present coursework or adjacent work as proficiency or tenure. Favor saved data over rescanning static boards.
- All of Kevin's projects may be used as sanitized claims per `.local/resumes/PROJECT-SHARING.md`; this waives no confidentiality and authorizes no application.
- Every tailored bullet needs a relevant measured number per `.local/resumes/MEASURED-BULLETS.md`.
- Résumé review: `fm-plan-review --mode neon` reviews text and the redacted page PNG as a harsh recruiter; Firstmate posts the numbered findings and marked preview per `.local/resumes/PR-PREVIEW-WORKFLOW.md`. At most 2 review rounds per résumé, then bring it to Kevin. The author's own claim is never acceptance.

# Plans

- Before any unattended run, save the proposed plan, review, approved plan and handoff in the private run directory, give Kevin the full path, and keep it out of Git.
