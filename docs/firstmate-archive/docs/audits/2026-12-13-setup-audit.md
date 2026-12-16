# Local setup audit: `ubuntu-h7`, 2026-12-13

Read-only snapshot taken before this file was written. State may have changed since.

**Bottom line:** docs, the planner wrapper and the OpenCode default are moved to the non-OpenAI stack. **Firstmate's live config still forces Codex and forbids Claude.** A supervised session started now would get contradictory instructions and likely dispatch `gpt-6.2-sol` workers.

## 1. CLI and wrapper plumbing

Versions: Claude Code `2.1.346`, OpenCode `v2.5.1`. `codex` is still installed.

| File | Mode | State |
|---|---|---|
| `~/.local/bin/fm-plan-review` | 775 | Identical to `linux-config/dot_local/bin/executable_fm-plan-review` |
| `~/.config/opencode/opencode.json` | 664 | Identical content to the `linux-config/dot_config/` copy |
| `~/.claude/settings.json` | 664 | Differs from repo copy, at least in `model` |
| `~/.config/firstmate/keys.env` | 600 | Exists; contents not read |

**`fm-plan-review`**
- `--mode neon` (default): `gemini-4-neon`, `store: false`, thinking `HIGH`.
- `--mode fable`: `claude-fable-5-2`, adaptive thinking, effort `high`, `max_tokens` 16384, ephemeral system-prompt cache. No `store` field.
- **No multimodal support.** `--file` is read as text, so PDFs and PNGs cannot be reviewed as images.
- No input-size cap and no usage or cost logging. Neon has no output-token cap.
- The Gemini key goes in the URL query string, not a header.
- Already-set environment variables override `keys.env`.
- Model slugs were not verified against a live API.

**OpenCode config**
- Model `opencode-go/glm-5.3`, variant `low`, `disabled_providers: ["openai"]`.
- Only `websearch` is explicitly allowed.
- Global plugins: three `axi` helpers and `fm-done-speak.js`.

**Claude Code settings**
- Live model is `sonnet`; the repo copy says `opus`, so applying it would switch the default to Opus.
- `permissions.defaultMode`: `bypassPermissions`.
- Global hooks: three `SessionStart` hooks (`gh-axi`, `chrome-devtools-axi`, `lavish-axi`). **No global Stop hook.**
- 18 enabled plugins, including `claude-mem`, `playwright`, `ponytail` and `caveman`. `~/.claude.json` adds the `context-mode` MCP; plugins supply more.

**Firstmate Stop hooks** (registered in `coding/firstmate/.claude/settings.json`, project-level only)
- `fm-turnend-guard.sh --claude`
- `fm-claude-stop-autoarm.sh` (`asyncRewake: true`, timeout 28800 s)
- `fm-host-mirror.sh hook claude` (timeout 10 s)

**Environment:** `ANTHROPIC_API_KEY` is not set in the audit's bash environment or in a new fish shell. Long-running processes' environments were not inspected.

## 2. Firstmate coordination state

Path: `/home/kevin/coding/firstmate`

### (a) Updated for Claude Code, OpenCode Go and `fm-plan-review`
- `linux-config/docs/firstmate.md`: operator guide for the new stack.
- `linux-config/dot_agents/skills/coordinated-plan/SKILL.md`: Neon or Fable planning, then an OpenCode Go worker on `glm-5.3`. Installed copy matches.
- `feedback-memory/feedback.log`, 2026-12-12 entry: new standing workflow, zero OpenAI, supersedes Codex-only.
- `docs/supervision-protocols/claude.md` and `opencode.md`: both protocols exist. OpenCode supervision needs a persistent TUI, not `opencode run`.
- `fm-verify-keys` exists. It makes billable calls and was not run.

### (b) Legacy or unwired
All these `config/` and `data/` files are git-ignored, so repo history will not show the conflict.

| File | Problem |
|---|---|
| `config/crew-harness`, `config/secondmate-harness` | `codex` |
| `config/crew-dispatch.json` | Default and only rule: `codex`, `gpt-6.2-sol`, `xhigh` |
| `config/brief-include.md` | "Codex-only agents… Never invoke Claude" |
| `config/supervision-host-off` | Carries a "Codex-only policy" note |
| `data/captain.md` | Standing "always Codex, never Claude" and "Standing Codex workflow" sections. No mention of `fm-plan-review` or OpenCode Go |
| `data/captain.md` (2026-12-12) | Already names a Claude Opus 5.5 résumé reviewer, contradicting the sections above |
| `firstmate-discord-bridge.service` | Running; mirrors a **Codex** conversation |
| `skills/night/agents/openai.yaml` in `linux-config` | OpenAI agent metadata remains |

- State metadata: 13 tasks on `codex`, 1 `claude`, 1 `opencode`.
- `state/.lock` names PID 88849, which was not among the harness processes listed. It is probably stale.
- No evidence found that the new routine has been tested end to end.

### (c) Intended kickoff
From `linux-config/docs/firstmate.md`:

```fish
cd /home/kevin/coding/firstmate
claude --resume      # or `claude` for a fresh session
```

Intended sequence:
1. `SessionStart` runs `fm-sessionstart-run.sh`.
2. You describe the outcome.
3. `fm-plan-review --mode neon --prompt "..." --file <evidence>`
4. Firstmate dispatches an OpenCode Go worker in an isolated worktree.
5. The Stop hook arms the watcher; on wake, `bin/fm-wake-drain.sh`.

**Fix the section 2(b) config before step 4.**

## 3. Job-search workflow

### Locations

| Path | Role |
|---|---|
| `~/coding/job-search-discord-mvp` | **Canonical** app and artifacts (private GitHub remote) |
| `~/coding/portfolio-site` | Résumé source, variants, layout and PDF scripts |
| `.local/resumes/` in the canonical repo | Private PDF archive and finalizer (untracked) |
| `~/coding/jd-capture-mvp` | Side MVP, no commits |
| `~/coding/firstmate/data/*job*`, `*resume*` | Past run evidence and overnight queues |
| `~/coding/openclaw` | Source of the job ledger tooling |

### Entry points (canonical repo)
- `src/forwarded-intake.py`, `forwarded_alerts.py`, `forwarded_review.py`: offline LinkedIn/Indeed digest pilot.
- `src/review-queue.mjs`: builds the review queue from an OpenClaw SQLite ledger; `--show ... --html` for browser review.
- `src/render.mjs`: renders the PDF. Needs `JOB_RESUME_MODULE` and `PORTFOLIO_ROOT`.
- `src/deliver.mjs`: `--verify-local`, `--send`, `--verify`.
- `scripts/check-resume-layout.py`, `scripts/setup-zoho-mail-oauth.py`.
- `.local/resumes/finalize-job.py [--post] review.json resume.pdf`: archive, index and post.
- `portfolio-site/scripts/`: `generate-resume-pdfs.mjs`, `validate-resume-pdfs.mjs`, `verify-resume-layout.mjs`, `calibrate-resume-layout.mjs`.

### How it runs now
1. **Input:** Zoho job alerts (read-only one-off pilot), employer Lever API JSON, or the OpenClaw ledger. No scheduled ingestion.
2. **Verify:** check the employer posting, eligibility and requisition identity (agent and human).
3. **Tailor:** pick bullets from `content/resume-bullet-bank.md`; each needs a measured number and approved evidence. Inputs are `candidate.json`, `evidence.json`, `approval.json`, `fit-review.json`.
4. **Render:** `render.mjs`, then check layout and page count with Poppler.
5. **Review:** one draft PR per requisition and variant; reviewer posts marked and clean redacted previews; revise until accepted.
6. **Output and tracking:** `finalize-job.py` archives under `.local/resumes/<family>/<company>/`, updates the index and posts PDF plus PNG to Discord.
7. **Apply:** manual.

### OpenAI/Codex dependencies and manual steps
- No OpenAI or Codex API calls found in the app's `src/` or `scripts/`, or in `portfolio-site/scripts/` (provider names appear in test fixtures and résumé project content).
- `finalize-job.py` depends on a pinned release of Firstmate's **Codex Discord bridge** (`data/discord-codex-bridge/releases/a8941e8d…`).
- `docs/resume-pr-review.md`, `WORKFLOW.md` and `PR-PREVIEW-WORKFLOW.md` still assign review or markup to **Charlie** (ChatGPT side), which conflicts with the new Claude Opus reviewer rule.
- `portfolio-site/prompts/coding-repos-resume-bullets.md` still produces a GPT editor prompt.
- Manual: writing the four input JSONs, visual inspection, setting `visualInspection: passed`, Discord environment variables, applying.

## 4. Uncommitted state and compute risks

### `git status`

| Repo | State |
|---|---|
| `linux-config` | 71 modified, 1 deleted, 86 untracked; level with `origin/main`. Mostly `docs`, `plans`, `tests`, `dot_config`, `dot_agents`, `scripts`. Includes an odd top-level `-R` entry |
| `firstmate` | 4 modified (session-lock fix, config doc, test), 4 untracked (including `.worktrees/`) |
| `job-search-discord-mvp` | 1 untracked (second bullet-bank file); open PRs #19, #23, #26 |
| `portfolio-site` | 15 modified, 31 untracked |
| `jd-capture-mvp` | 11 untracked, no commits |

### Token and quota traps
1. **`xhigh` defaults:** dispatch config and `captain.md` push `xhigh`. Moving these to Claude or GLM without lowering effort would drain quota fast.
2. **Unbounded review loop:** Opus medium repeats every résumé revision until satisfied, with no round cap seen.
3. **Large coordinator context:** `AGENTS.md` 51 KB, `captain.md` 17 KB, `backlog.md` 134 KB, plus 18 plugins and several hooks. `captain.md` exceeds the 7500 startup memory budget if that figure is in bytes (unit not checked).
4. **Background Claude usage:** `claude-mem` worker is running, and stream-json `claude --model=sonnet` processes were live. They likely count against Claude Pro.
5. **Long-lived sessions:** two `claude` processes about 17 h old, plus several `opencode` processes.
6. **Overnight continuity rules:** `captain.md` asks for refilled queues and successor packs, which favors nonstop consumption.
7. **Opus default drift:** repo settings say `opus`.
8. **Fable:** draws a small prepaid reserve, and `--file` has no size limit.
9. **Permissions:** `bypassPermissions` lets unattended sessions act without prompts.

The OpenCode default (`glm-5.3`, `low`) is conservative. A spawn with `--effort` overrides the variant.

## Open questions / gaps

1. Should the Codex-only rules in `captain.md` and `config/*` be retired? They conflict with the 2026-12-12 standing workflow.
2. Which should be the live Claude default, `sonnet` or `opus`?
3. Who owns résumé review and markup now, Charlie or the Claude Opus worker?
4. Does the Discord bridge need a Claude replacement, or can `finalize-job.py` be decoupled from it?
5. Is image review needed in `fm-plan-review`, or will the Claude reviewer handle all visual checks?
6. What are the weekly caps and stop thresholds for Claude Pro and OpenCode Go? No current usage was read.
7. Not verified: OpenCode Go login, API key validity, model slug availability, and an end-to-end supervised run.
8. Not checked: whether scheduled user timers (`second-brain-*`, skill syncs) call LLMs.
