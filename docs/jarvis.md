# Jarvis

Jarvis is a harness-agnostic Discord bridge. It connects one Discord bot to
agent CLI orchestrators, so you can chat with Claude, OpenCode, or any future
harness from Discord channels and threads. This guide covers install, server
setup, commands, files, approvals, rollback, and verification.

## What Jarvis is

Jarvis replaces the Claude-only `fm-firstmate-channels` plugin with a small,
standalone bridge that lives in `linux-config`. It drops the Firstmate
dependency, cuts the ~77k-token startup bloat, and treats every orchestrator as
a CLI adapter rather than hard-coded logic.

**Architecture:**

- **One bridge process, one Discord gateway connection.** The bridge is
  `bridge.ts`, run by `jarvis start` as the `jarvis-bridge.service` user unit.
- **Harness adapters.** `harnesses.json` holds one entry per orchestrator:
  an argv template plus JSON paths for reply text and session id. The adapter
  contract is prompt + session id + model + workdir in, reply text + session
  id out. Adapters run with `cwd = workdir`, no shell (argv array), stdin
  closed; non-zero exit or a 600 s timeout becomes an error reply.
- **The 1214 messenger is the default for every chat:**
  `{"harness": "opencode", "model": "opencode-go/deepseek-v4.1-flash", "effort": "low"}`.
  Model aliases live in `harnesses.json`: `1214` -> `opencode-go/deepseek-v4.1-flash`,
  `1214-free` -> `opencode/deepseek-v4.1-flash-free`, `sonnet`, `opus`, `haiku`
  (claude), and `glm` -> `zai-coding-plan/glm-5.4`.
- **Overrides are per chat.** Channels and threads can override harness, model,
  effort, and workdir with slash commands. Picking `claude` with no model sets
  `haiku` + `medium`. `glm` is explicit `/model` only.
- **Per-channel bindings** are saved with `/bind`; thread state lives in
  `sessions.json`.

## Install

1. Run `refresh-config` (`rf`) in `linux-config` to apply the chezmoi files
   (`dot_local/share/jarvis` -> `~/.local/share/jarvis`,
   `dot_local/bin/executable_jarvis`, systemd unit).
2. Run `./scripts/executable_setup-jarvis-systemd` to install the repo-managed
   `jarvis-bridge.service` user unit, reload systemd, enable it on login, and
   start or restart it. No `sudo` needed. `--check` validates without changes.
3. Run `jarvis setup`.

`jarvis setup` is idempotent and never deletes. There are exactly two manual
steps, both about 30 seconds, one time:

1. In the Discord app, create an empty server: **+ -> Create My Own -> name it**.
   Discord has deprecated guild creation by apps.
2. Click the invite link that `jarvis setup` prints. It already carries the
   `bot` + `applications.commands` scopes and Administrator permission.

Everything else is automated by `jarvis setup [--guild <id>] [--dry-run]`:

- Finds the guild: with no `--guild`, it waits for the bot to join and picks the
  one unconfigured guild.
- Sets server notifications to mentions-only (the only default Discord lets a
  bot set; per-device mute/notifications stay manual).
- Creates categories, channels, forum tags, permissions, and read-only
  overwrites.
- Reorders categories and channels to match `server-layout.json` on every run,
  moving existing channels between categories without recreating them.
  Extra categories (such as Discord defaults) stay just before the last
  category, so `#jarvis` is first and `#bts` is last.
- Creates one webhook per signal and inbox channel and writes the URLs to
  `~/.config/jarvis/webhooks.env` (0600).
- Registers slash commands and aliases as guild-scoped commands, so they appear
  instantly.
- Writes `channels.json` and merges the TALK/CONTROL channel ids into
  `access.json` (taking a backup first).
- Copies the bot token once from `~/.claude/channels/discord/.env` to
  `~/.config/jarvis/.env` (0600).
- Seeds the owner id from `~/.claude/channels/discord/access.json`
  `allowFrom[0]` when `access.json` has no owner.

## Channel layout

Ordered most important/used to least: `#jarvis` first, `#bts` last.

| Category | Channel | Purpose |
|---|---|---|
| TALK | `#jarvis` | Neutral home workdir (`~/.local/state/jarvis/home`) |
| TALK | `#lc` | `~/linux-config` |
| TALK | `#<project>` | One per repo, bound to its workdir |
| TALK | `#tasks` | Forum; tags `queued`/`running`/`needs-approval`/`done`, one post = one session |
| CONTROL | `#approvals` | Approval challenges; one of the two ping channels |
| INBOX | `#capture` | Appends to second-brain, reacts ✅, no LLM |
| INBOX | `#digest` | Digest inbox |
| SIGNALS | `#pr-ready` | Read-only webhook, muted, $0; the other ping channel |
| SIGNALS | `#ci` | Read-only webhook, muted |
| SIGNALS | `#quota` | ai-pace webhook, alert at 70% |
| SIGNALS | `#usage-alert` | All quota-provider usage updates every 10% (webhook) |
| SIGNALS | `#health` | Webhook for failed user units |
| SIGNALS | `#night-runs` | Read-only webhook, muted |
| SIGNALS | `#incidents` | Webhook for new postmortems |
| LATER | `#bts` | v2: subagent dispatch summaries via per-agent webhooks |

All TALK channels use the 1214 messenger default and differ only in workdir.
`#bts` is a v2 feature. There is no job-search or resume channel by design:
resume content and PII never go to Discord.

## Slash commands

Definitions live in `dot_local/share/jarvis/commands.json`. Every command is
registered under its canonical name and each alias, because Discord has no
native aliases; the bridge maps alias -> canonical. Interactions are
acknowledged within 3 seconds and never spawn an agent inline. Every
interaction checks `user.id == owner`; anyone else gets an ephemeral refusal.

| Command | Alias | Argument | Notes |
|---|---|---|---|
| `/harness` | `/h` | `opencode\|claude` | Setting claude with no model picks haiku medium |
| `/model` | `/m` | model id or alias | Autocomplete lists short aliases (`1214`, `1214-free`, `glm`, ...) and real ids; picking a Claude model switches harness to claude, anything else to opencode |
| `/effort` | `/e` | `low\|medium\|high` | |
| `/default` | `/d` | none | Reset chat to the 1214 messenger default |
| `/new` | `/n` | none | Start a fresh session |
| `/cd` | `/c` | directory | Autocomplete `~/coding/*`, `~/linux-config` (25 choices, filtered) |
| `/status` | `/s` | none | Ephemeral chat state |
| `/bind` | `/b` | none | Save current state as this channel's default |
| `/approve` | `/a` | approval id | Approve/Deny buttons also work |
| `/deny` | `/x` | approval id | |
| `/remind` | `/r` | description, when, optional user | `12h`, `15m`, `2d`, or military time `17:30`, `17.30`, `1730`; optional user target defaults to self; same chat, 0600 `reminders.json` |

**Plain messages:** no read-back echo is posted. Every harness turn is prompted
to start its reply with a one-line `🪨 understood:` paraphrase. The bridge posts
that paraphrase as its own Discord reply to the user's message — for OpenCode
as soon as its first leading text event arrives, before the turn finishes — then
the reply body, then a separate message containing only the copy-paste resume command
(`claude --resume <id>` or `opencode -s <id>`), with no label or code fence, so
the whole resume message can be copied. Resume commands reopen the existing
session at its completed turn without sending a new prompt. Each
new task message starts a fresh session; replying to one of that task's user or
bot messages continues the same session. Different tasks in one channel run in
parallel, while follow-ups to one session serialize. Sending `wsg` returns a
check-in with the chat's run state, queue counts, and resume command. Queued
prompts are persisted to `pending.json` and replayed after a bridge restart; a
restart still kills the in-flight turn, so make `jarvis restart` the last action
of a Discord-driven turn.

**DM fallbacks:** in DMs use `!` text commands with the same names or short
aliases, for example `!h claude`, `!m opus`, `!e high`, `!s`, `!d`.

**Optional address:** a leading `jarvis` address is optional and stripped
before handling, so `health` and `jarvis health` behave identically.

**Reminders:** `/remind take pills 12h` or `/remind call mom 17.30`. Use the
optional `user` option to mention someone else when the reminder is due; leave
it empty to mention yourself. In `!remind`/`!r` fallback text, put a leading
mention such as `!r <@userId> take pills 12h` for another user. Clock times use
the local 24-hour clock and assume today; a time already passed rolls to
tomorrow. The bridge checks every 15 s and posts due reminders back to the same
chat (mentioning the target user in guild channels) through the privacy filter.

**Guild capabilities:** `~/.config/jarvis/access.json` can include a
`policies` object to limit guilds or channels to specific capabilities:
`remind`, `commands`, `agent`, and `approvals`. Example reminders-only guild
(for example `hevin`, guild `430798446723727367`):

```json
"policies": {
  "guilds": {
    "430798446723727367": { "capabilities": ["remind"] }
  }
}
```

Channel policies override guild policies, threads inherit the parent channel
policy, and guilds without a policy keep all capabilities. Unknown capability
names are ignored; an empty capability list denies everything. In a
reminders-only guild the owner can use `!r`/`!remind` and `/remind`; on start
the bridge syncs each policy guild's slash commands from its capabilities
(reminders-only guilds get only `remind`/`r`, without admin-only visibility).
Plain messages and other commands get no agent turn, approval, or PC control.
The PC `Jarvis` guild
(`1582831201968980202`) keeps full control with all four capabilities.


## `jarvis` CLI

| Subcommand | What it does |
|---|---|
| `jarvis start` | Starts the bridge service; installs `node_modules` if missing; refuses if `fm-firstmate-channels` is running |
| `jarvis stop` | Stops the bridge service |
| `jarvis restart` | Restarts the bridge service |
| `jarvis status` | Shows bridge and old-plugin service status |
| `jarvis setup [--guild <id>] [--dry-run]` | Idempotent Discord server and config setup |
| `jarvis post <key> [--ping]` | Posts stdin to a webhook channel by channel key (e.g. `quota`), after the privacy filter |
| `jarvis bridge` | Runs the bridge foreground process (used by the service) |
| `jarvis doctor [--plain]` | One-shot health table: token file/mode, owner, guild id, service, legacy plugin, `bun`/`opencode`/`claude`, privacy filter, GET-only webhook checks, and recent journal online line; exits nonzero on failures |
| `jarvis healthcheck` | Runs `doctor`; silent and exit 0 when healthy, otherwise posts the `FAIL` lines plus an owner ping to the server `#health` webhook and exits 1. Run daily at 16:00 America/Toronto by `jarvis-healthcheck.timer` (enable with `systemctl --user enable --now jarvis-healthcheck.timer`); replaces the retired Firstmate `fm-discord-healthcheck.timer` owner DM |
| `jarvis test [opencode\|claude] [--plain]` | Live adapter round-trip without Discord: two scoped-profile turns with session resume, allowed probe-file creation, and denied probe `sudo`; progress goes to stderr |
| `jarvis logs [-f] [--plain]` | Wraps `journalctl --user -u jarvis-bridge.service`; `-f` follows |
| `jarvis sessions [--reset <chat>] [--plain]` | Lists saved sessions from `sessions.json`; `--reset` removes one chat (0600) and warns when the active bridge needs a restart |
| `jarvis approvals [--plain]` | Lists approval ids with derived `pending`/`used`/`expired` status (24 h TTL), chat, created time, and prompt |
| `jarvis ping <key> [--plain]` | Sends a test line to a webhook channel through the privacy-filtered `post` path |

All operator commands support `--plain` (ASCII, no color, no emoji). Default
output uses an emoji-headed view with aligned columns; ANSI color appears only
on a TTY and is disabled by `NO_COLOR`. `jarvis test` invokes
`dot_local/share/jarvis/probe.ts`, which reuses `buildArgv`, `buildEnv`, and
`parseOutput` from `bridge.ts` in an isolated temp workdir.

## Files

All config lives under `JARVIS_CONFIG_DIR` (default `~/.config/jarvis`) and
state under `JARVIS_STATE_DIR` (default `~/.local/state/jarvis`). Tests set both
to temp directories.

| Path | Mode | Owner | Content |
|---|---|---|---|
| `~/.config/jarvis/.env` | 0600 | launcher | `DISCORD_BOT_TOKEN=...`, copied once from `~/.claude/channels/discord/.env` |
| `~/.config/jarvis/access.json` | 0600 | setup | `{"owner": "<userId>", "channels": ["<channelId>", ...], "policies": {"guilds": {"<guildId>": {"capabilities": [...]}}}}` |
| `~/.config/jarvis/channels.json` | 0600 | setup, `/bind` | `{"<channelId>": {"key", "harness", "model", "effort", "workdir"}}` |
| `~/.config/jarvis/webhooks.env` | 0600 | setup | `JARVIS_WEBHOOK_<KEY>=https://discord.com/api/webhooks/...` |
| `~/.local/state/jarvis/sessions.json` | 0600 | bridge | `{"<sessionKey>": {"harness","model","effort","workdir","session_id"}}`; channel/thread ids or per-task `msg:<channelId>:<messageId>` chains |
| `~/.local/state/jarvis/message-sessions.json` | 0600 | bridge | `{"<discordMessageId>": "<sessionKey>"}` for reply-based continuation of a task session |
| `~/.local/state/jarvis/approvals.json` | 0600 | bridge | `{"<id>": {"chat","prompt","created","used"}}` |
| `~/.local/state/jarvis/reminders.json` | 0600 | bridge | `{"<id>": {"chat","text","dueAt","created","target"?}}` |
| `~/.local/state/jarvis/pending.json` | 0600 | bridge | Queued and in-flight prompts waiting for a turn; replayed on restart |
| `~/.local/state/jarvis/home/` | dir | launcher | Neutral default workdir with tiny `AGENTS.md` + `CLAUDE.md` seeding the `caveman` and `discord-output` skills |
| `~/.local/state/jarvis/guild-id` | 0600 | setup | Configured guild snowflake |

Channel keys: `jarvis lc tasks approvals bts pr-ready ci night-runs quota
health incidents capture digest`. A webhook env name is `JARVIS_WEBHOOK_` plus
the key upper-cased with `-` -> `_` (e.g. `pr-ready` -> `JARVIS_WEBHOOK_PR_READY`).

## Approvals

Normal bridge turns always run the approved profile for every harness, with no
approval challenge:

- claude: `--permission-mode bypassPermissions` with `--setting-sources ""`.
- opencode: `run --standalone` with `OPENCODE_CONFIG_CONTENT` allowing every
  action and resource.

The older safe profile remains only for the `jarvis test` adapter probe:
claude uses `--restricted --permission-mode acceptEdits --allowedTools ...`,
and opencode denies `external_directory` while asking for privileged shell
commands. The `APPROVE <id>` challenge path, owner-only single-use
Approve/Deny buttons, `/approve <id>`, and `/deny <id>` remain available as a
fallback. Approval records live in `approvals.json`.

## Usage notifications

`claude-usage-notify` (systemd user timer `claude-usage-notify.timer`, every 5
minutes) reads all quota providers through `quota-axi --json --max-age 4m`
(Claude, Codex, Z.ai, OpenCode Go, Cursor, and any other provider with usage
windows) and posts to the channel in
`~/.config/jarvis/claude-usage-notify.json` (`{"channelId": "..."}`) using the
bot token. For each provider it announces the first reading, each new reset
window, and every 10% used crossing (10, 20, ..., 100) across every quota
window, including session, week, month, rolling, and long windows. Stale quota
readings are skipped without changing state; last-seen buckets live per
provider in `~/.local/state/jarvis/claude-usage-notify.json`. Legacy
Claude-only state is migrated automatically.

## Privacy filter

`privacy-filter.py` reads text on stdin. Exit 0 prints sanitized text to stdout;
any non-zero exit or timeout means **do not post**. Every outbound Discord text
— bridge replies and `jarvis post` — passes through it. The filter fails closed.

## Adding a harness

Add one entry to `harnesses.json` (argv template plus JSON paths for reply and
session). No bridge code changes are needed. General contract:

- Input: prompt, session id (nullable), model, effort, workdir.
- Output: reply text, session id.
- Run with `cwd = workdir`, no shell, stdin closed; non-zero exit or timeout is
  an error reply.

## Deferred

- Codex harness (`codex exec resume {session} {prompt} --json`) is on the
  backburner.
- `#bts` subagent dispatch summaries are planned for v2.
- Job-search/resume channels are excluded by design.

## Rollback

```sh
jarvis stop && fm-firstmate-channels start
```

Never run both at once: `jarvis-bridge` and the old `fm-firstmate-channels`
plugin share one bot token and would both answer, causing double replies. The
`jarvis` launcher refuses to start while the old plugin is running. Do not name
the new systemd unit `firstmate-discord-bridge.service`; that unit stays
disabled.

## Verification checklist

After `rf` and setup, confirm:

- [ ] `cd ~/linux-config/.worktrees/jarvis/dot_local/share/jarvis && bun test` passes.
- [ ] `bash tests/scripts/executable_jarvis_test.sh` passes.
- [ ] `jarvis setup --guild <id> --dry-run`, then a real run, then a rerun
      reports "created 0".
- [ ] `jarvis start`; a message in `#jarvis` gets a ds reply.
- [ ] `/h claude` gets a Sonnet reply.
- [ ] `/s` shows the override; `/d` reverts to ds.
- [ ] Both `/harness` and `/h` appear in the Discord command picker.
- [ ] A second message resumes the same session.
- [ ] `jarvis post quota < /dev/null` posts fine; a fake token posts nothing.
- [ ] `jarvis doctor --plain` exits 0 and every check says `OK`; a broken
      token mode or stopped service makes it exit 1.
- [ ] `systemctl --user list-timers jarvis-healthcheck.timer` shows the next
      16:00 run; `jarvis healthcheck` is silent when healthy.
- [ ] `jarvis logs --plain` shows bridge lines; `jarvis logs -f` follows them;
      `jarvis sessions --plain` and `jarvis approvals --plain` match state JSON.
- [ ] `jarvis ping quota --plain` posts a test line and `jarvis test opencode`
      (then `claude` as needed) passes both scoped-profile turns with the probe
      file created and the probe `sudo` command denied.
- [ ] Rollback works: `jarvis stop && fm-firstmate-channels start`.

See also `plans/jarvis-discord-bridge.md` for the full design,
`prompts/firstmate-harness-agnostic-bridge-review.md` for the brief review, and
[Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md) for the live
model-by-model checklist with expected replies.
