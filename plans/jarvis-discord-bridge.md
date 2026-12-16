# ExecPlan: Jarvis — Firstmate-free, harness-agnostic Discord bridge

## Context
Kevin wants Discord back-and-forth with any agent orchestrator, starting with `claude` and `opencode`. Codex goes on the backburner.

Today's setup is a Claude-only MCP channel plugin. It lives inside Firstmate (upstream `kunchenguid/firstmate`, with Kevin's commits local only). It causes about 77k tokens of startup bloat and is coupled to Firstmate rules.

Decision (2026-12-16):
- Drop the Firstmate dependency. Jarvis lives in linux-config.
- Fork Firstmate to Kevin's GitHub only to preserve his local commits.
- The web-AI brief was reviewed: it is truncated, has stale facts, and lacks an approval design. Those gaps are fixed by this plan.

## Design
**Contract:** one bridge process, one Discord gateway connection. Every orchestrator is a CLI adapter:
**prompt + session id + model + workdir in → reply text + session id out.**

- `harnesses.json` (one entry per orchestrator: argv template + JSON paths for reply and session):
  - `claude`: `claude -p {prompt} --resume {session} --model {model} --effort {effort} --output-format json` (reply `.result`, session `.session_id`)
  - `opencode`: `opencode run {prompt} -s {session} -m {model}#{effort} --format json`
  - `codex` (Deferred, noted only): `codex exec resume {session} {prompt} --json`
  - Any other orchestrator = add one config entry.
- **Model defaults:**
  - Every chat, channel and thread defaults to the messenger: `opencode` + `opencode-go/deepseek-v4.1-flash` `low` ("ds 1214").
  - Anything else is a per-chat override:
    - `/h claude` → `sonnet` `medium`
    - `/m opus` → opus, explicit only
  - `zai-coding-plan/glm-5.4`: explicit `/m` only, with `fm-model-router` caps.
  - Subagents: always `opencode-go/deepseek-v4.1-flash#low`. A claude orchestrator dispatches them through `opencode run`, not its Task tool.
- **Per-channel bindings:** `~/.config/jarvis/channels.json` `{channelId: {key, harness, model, effort, workdir}}`. Thread state is stored in `~/.local/state/jarvis/sessions.json`.
- **Commands:** see the slash table below. There is no `/use`: harness, model and effort are split into short commands.
- **Slash commands (own server):**
  - Registered guild-scoped by `jarvis setup`, so they appear instantly. Global commands can take up to 1 hour.
  - Each command has a short alias. Discord has no native aliases, so setup registers both names. `commands.json` has an `aliases` field and the bridge maps alias → canonical.

    | Command | Alias | Arg |
    |---|---|---|
    | `/harness` | `/h` | `opencode\|claude`. Picking a harness also sets its default model: claude → sonnet medium. |
    | `/model` | `/m` | autocomplete from the current harness's model list |
    | `/effort` | `/e` | `low\|medium\|high` |
    | `/default` | `/d` | back to ds messenger |
    | `/new` | `/n` | fresh session |
    | `/cd` | `/c` | autocomplete `~/coding/*`, `~/linux-config` (25-choice cap, filtered as you type) |
    | `/status` | `/s` | ephemeral |
    | `/bind` | `/b` | save the current state as this channel's default |
    | `/approve` | `/a` | id (buttons also work) |
    | `/deny` | `/x` | id |
  - DM `!` fallbacks use the same short names, e.g. `!h claude`, `!m opus`.
  - The bridge checks the owner on every interaction. `default_member_permissions` = Administrator.
  - Approval challenges carry Approve/Deny buttons: owner-only, single-use. Typing `APPROVE <id>` still works.
  - DMs fall back to `!` text commands.
  - The definitions live in `commands.json`. It is a scaffold I commit in step 0: shard B registers the commands, shard A handles them.
- **Message loop:** allowlist → per-chat FIFO queue → spawn adapter (typing indicator, timeout) → parse → privacy filter (fail closed) → chunk → reply.
- **Approvals:**
  - Runs use a safe permission profile: claude `--permission-mode`/`--allowedTools`, opencode `permission` config.
  - A blocked action ends the turn with an `APPROVE <id>` challenge in `#approvals`.
  - The approval re-runs that turn once with an expanded profile.
- **Workdir:**
  - The default neutral workdir is `~/.local/state/jarvis/home` with a tiny `CLAUDE.md`/`AGENTS.md`. This fixes the 77k bloat.
  - Project channels bind their repo.
- **Single gateway:**
  - The old `fm-firstmate-channels` plugin and `jarvis-bridge` must never run at the same time, because they share one bot token and would double-reply.
  - The launcher refuses to start if the other one is running.

## Discord server (Kevin creates it empty + invites bot; the script does the rest)
Discord has deprecated guild creation by apps, so that one step is manual. `jarvis setup [--guild <id>] [--dry-run]` is idempotent and never deletes.
- Manual (about 30s, one time):
  1. In the Discord app, click + → Create My Own → name it.
  2. Open the invite link `jarvis setup` prints. It already has `bot` + `applications.commands` scopes and Administrator, so it is one click.
- Automated:
  - It finds the guild: with no `--guild`, setup waits for the bot to join and picks the one unconfigured guild.
  - Everything else: notifications, categories, channels, forum tags, permissions, webhooks, slash commands + aliases, `channels.json`, allowlist.
- Not automatable: per-device mute and notification settings. Discord only lets a bot set the server default (mentions-only), and setup does that.
- **TALK:**
  - `#jarvis` (neutral home)
  - `#lc` (`~/linux-config`)
  - All TALK channels bind the ds messenger default and differ only in workdir.
  - `#<project>` per repo
  - `#tasks` forum (tags `queued`/`running`/`needs-approval`/`done`, one post = one session)
- **CONTROL:**
  - `#approvals` (the only ping besides `#pr-ready`)
  - `#bts` (v2: subagent dispatch summaries via per-agent webhooks)
- **SIGNALS** (webhook, read-only, muted, $0):
  - `#pr-ready`
  - `#ci`
  - `#night-runs`
  - `#quota` (ai-pace, alert at 70%)
  - `#health` (failed user units)
  - `#incidents` (new postmortem)
- **INBOX:**
  - `#capture` (append to second-brain, ✅, no LLM)
  - `#digest`
- **Excluded:** any job-search/resume channel. Resume content and PII never go to Discord.
- **Setup steps:**
  - Sets server notifications to mentions-only.
  - Creates the channels, tags and read-only overwrites.
  - Creates one webhook per signal/inbox channel and writes the URLs to `~/.config/jarvis/webhooks.env` (0600).
  - Writes `channels.json`.
  - Merges the TALK/CONTROL ids into `~/.config/jarvis/access.json`, taking a backup first.

## Files (all in lc; chezmoi applies `dot_local/share/jarvis` → `~/.local/share/jarvis`)
| Path | Role |
|---|---|
| `dot_local/share/jarvis/package.json`, `bun.lock` | discord.js only. node_modules lives in the target dir and is never tracked. |
| `dot_local/share/jarvis/contract.md` | shared contract (channel keys, file paths, schemas) |
| `dot_local/share/jarvis/bridge.ts` + `bridge.test.ts` | gateway, allowlist, queue, adapters, commands, approvals, state |
| `dot_local/share/jarvis/harnesses.json` | adapter table |
| `dot_local/share/jarvis/setup-server.ts` + test, `server-layout.json` | server setup |
| `dot_local/share/jarvis/privacy-filter.py` | copied from Firstmate `bin/fm-discord-privacy-filter.py` (69 lines), with attribution |
| `dot_local/bin/executable_jarvis` + `tests/scripts/executable_jarvis_test.sh` | `jarvis start\|stop\|status\|setup\|post <key> [--ping]`. Runs `bun install` if node_modules is missing. Copies the bot token once from `~/.claude/channels/discord/.env` to `~/.config/jarvis/.env` (0600). |
| `dot_config/systemd/user/jarvis-bridge.service` | new unit. `firstmate-discord-bridge.service` stays disabled. |
| `docs/jarvis.md` | setup, commands, rollback, "Deferred: codex harness" |
| `prompts/firstmate-harness-agnostic-bridge-review.md` | paste-back review of the web-AI brief |

Untouched: Firstmate code, `fm-firstmate-channels` (kept for rollback), and the pre-existing dirty lc files on `main`.

## Execution: xqc-swarm, Sonnet 5.5 medium coordinates (Opus until 2026-12-16), "1214" workers
"1214" = `opencode-go/deepseek-v4.1-flash#low` (OpenCode Go DeepSeek V4.1 Flash, effort low). `harnesses.json` also maps the model alias `1214`, so `/m 1214` works.

0. **Prep (me):**
   1. Save memories:
      - feedback: Claude plans in lc are kept as docs under `plans/<slug>.md`.
      - user: "1214" = `opencode-go/deepseek-v4.1-flash#low`, the default swarm worker and Discord messenger.
      - Also append both to `dot_agents/skills/feedback-memory/feedback.log` (canonical, append-only).
   2. `git worktree add -b feat/jarvis .worktrees/jarvis` off lc HEAD.
   3. Copy this plan to `.worktrees/jarvis/plans/jarvis-discord-bridge.md` in `.agent/PLANS.md` format, with checkboxes, risks and an evidence log. Keep it updated per merge and commit it with the work.
   4. Commit the scaffold: `package.json`, `bun.lock`, `contract.md`, `commands.json`.
   5. Probe that `opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "say ok"` works.
1. **Launch 4 workers in one message** as background Bash. Each worker has its own worktree off `feat/jarvis` (`swarm/<shard>`), a standalone brief with the contract pasted in, and forbidden files listed.

   | Shard | Owned files | Done-check |
   |---|---|---|
   | A bridge | `bridge.ts`, `bridge.test.ts`, `harnesses.json` | `bun test bridge.test.ts` exit 0 (adapter argv, session parse, queue order, filter blocks fake token, `/m` validation, alias→canonical mapping, slash interaction handler incl. owner check + Approve/Deny button single-use) |
   | B setup | `setup-server.ts`, `setup-server.test.ts`, `server-layout.json` | `bun test setup-server.test.ts` exit 0 (first run creates all, rerun creates none, webhook reused, access merge keeps entries, guild commands upserted from `commands.json` without duplicates) |
   | C launcher | `executable_jarvis`, its test, `privacy-filter.py`, `jarvis-bridge.service` | test exit 0 (stub bun/curl; `post` blocked on fake token; refuses start while old plugin runs); `shellcheck` clean |
   | D docs | `docs/jarvis.md`, review prompt | sections present: setup, commands, rollback, Deferred codex |

   Forbidden for every worker:
   - any file outside its own row
   - `package.json`/lockfile
   - push, PR, `git stash`
2. **Verify + merge (me):** rerun each check and read each diff, one retry per worker. Merge A, B, C, D into `feat/jarvis` one at a time, running all tests after each merge. Then remove and prune the worktrees.
3. **Firstmate fork:**
   1. Run lc `audit-public-history` on the Firstmate commits first, because the fork is public.
   2. `gh repo fork kunchenguid/firstmate --remote --remote-name kevin`.
   3. `git push kevin main`.
4. **Before any lc push** of `feat/jarvis`, ask Kevin (swarm rule). `rf` happens after the merge to lc main.

## Verification
- `cd ~/linux-config/.worktrees/jarvis/dot_local/share/jarvis && bun test` passes.
- `bash tests/scripts/executable_jarvis_test.sh` passes.
- After `rf`:
  - `jarvis setup --guild <id> --dry-run`, then a real run, then a rerun that shows "created 0".
  - `jarvis start`. A message in `#jarvis` gets a ds reply.
  - `/h claude` gets a Sonnet reply.
  - `/s` shows the override. `/d` reverts to ds.
  - Both `/harness` and `/h` appear in the picker.
  - A second message resumes the same session.
  - `jarvis post quota < /dev/null` posts fine. A fake token posts nothing.
- Rollback: `jarvis stop && fm-firstmate-channels start`.

## Assumptions
- `claude -p --resume` and `opencode run -s` resume sessions headlessly (both `--help` outputs checked 2026-12-16).
- The existing bot token in `~/.claude/channels/discord/.env` has the Message Content intent enabled. The current plugin works, so this is likely, but it is unverified.
- `opencode` accepts `provider/model#variant` for effort (`opencode run --help`). The `#low` probe in step 0.5 confirms it.
- Discord app guild creation is deprecated, so server creation is manual.

## Protected State
- lc `main` checkout has 33 pre-existing dirty or untracked paths, snapshotted in the scratchpad. They are never staged or touched. All work happens in `.worktrees/jarvis`.
- Firstmate repo: no code edits. The only planned action is fork + push.
- `firstmate-discord-bridge.service` stays disabled.

## Checklist
- [x] Save memories + append feedback.log (1214 alias, plans-as-docs).
- [x] Create `.worktrees/jarvis` on `feat/jarvis` off HEAD `392d0bc`.
- [x] Write this ExecPlan.
- [x] Scaffold commit: package.json, bun.lock, contract.md, commands.json.
- [x] Probe 1214 worker command.
- [x] Launch shards A–D.
- [x] Verify + merge A.
- [x] Verify + merge B.
- [x] Verify + merge C.
- [x] Verify + merge D.
- [x] Remove + prune swarm worktrees.
- [x] Firstmate preserved: Kevin-Mok/firstmate (private, pre-existing) diverged (local +3 / remote +7), so local main pushed to branch `local-main-2026-12-16` (886b7b7b) instead of rewriting.
- [x] Kevin said "ship it": rebased onto main (feedback.log conflict, both sides kept), 62 tests + launcher tests pass, pushed 2dea7a6, `rf` REFRESH COMPLETE.
- [ ] Live Discord checks (Verification section).

## Risks
- **Double gateway:** two processes on one token double-reply. Mitigation: the launcher mutual-exclusion check.
- **Headless approvals:** a too-narrow safe profile makes ds stall on every write. Tune the allowedTools list after live use.
- **Discord interaction timing:** interactions must be acked within 3s. Slash handlers reply immediately and never spawn agents inline.
- **Worker quality:** 1214 output is verified by rerunning checks and reading the diffs. One retry, then the coordinator fixes it.

## Verification Evidence
_(fill per merge: command, expected, observed, exit)_
- D merged 6518627: file + grep checks, exit 0.
- B merged 4523b71: `bun test` 7 pass. Retry fixed guild auto-detect (could have modified an unrelated server).
- C merged 3e3004c: launcher test PASS, shellcheck clean. Retry fixed legacy detection; live `jarvis bridge` against the running plugin refused with exit 3.
- Probe: `opencode run --standalone` + `OPENCODE_CONFIG_CONTENT` ask rules, without `--auto`, auto-rejects shell/edit and emits `tool_use` status `error`.
- Scaffold commit 4ad3eb4; privacy gate PASS.
- `opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "Reply with exactly: ok"` → `ok`, exit 0.

## Review Notes
- Rollback: `jarvis stop && fm-firstmate-channels start`. The old plugin and launcher stay untouched.

- A (bridge) first pass rejected despite 31 green tests: fail-open owner check, opencode `--auto`, approvals never created, `~` workdirs silently ignored, opencode models not loaded, commands blocked behind the queue, pipe deadlock risk. One retry sent.
- Approval rerun runs the whole turn with full permissions, not just the listed actions. Tradeoff accepted for v1; the challenge message says so.
- Live adapter test (both harnesses, no Discord) found what 59 unit tests missed: claude emits a JSON event array here (reply and session were empty), and `acceptEdits` plus user allow rules was not a safe profile. Coordinator fixed both test-first: 62 pass; two-turn resume works on both; `touch` denied on both and no file created.
- Not tested: anything over real Discord (gateway, slash commands, buttons, setup).
