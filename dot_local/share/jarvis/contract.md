# Jarvis shared contract

Every Jarvis component follows this file. Source lives in linux-config at
`dot_local/share/jarvis/`; chezmoi installs it to `~/.local/share/jarvis/`.
Runtime: Bun 1.3+, `discord.js` ^14 (only dependency). Tests: `bun test`.

## Paths

| Path | Mode | Owner | Content |
|---|---|---|---|
| `~/.config/jarvis/.env` | 0600 | launcher | `DISCORD_BOT_TOKEN=...` (copied once from `~/.claude/channels/discord/.env`) |
| `~/.config/jarvis/access.json` | 0600 | setup | `{"owner": "<userId>", "channels": ["<channelId>", ...], "policies": {"guilds": {"<guildId>": {"capabilities": ["remind"]}}}}` |
| `~/.config/jarvis/channels.json` | 0600 | setup, `/bind` | `{"<channelId>": {"key", "harness", "model", "effort", "workdir", "personality", "personality_version"?}}` |
| `~/coding/jarvis-personalities/personas/` | 0600 files | private repo | Default source for `jarvis`, `me`, and `leo` personas (`JARVIS_PERSONALITIES_DIR` overrides; `JARVIS_*_PERSONA_FILE` overrides one file) |
| `~/coding/jarvis-personalities/assets/leo/` | 0600 files | private repo | Optional `leo` state GIFs (`JARVIS_LEO_ASSET_DIR` overrides); thinking placeholder is deleted after the reply |
| `~/.config/jarvis/personality-{jarvis,me,leo}.md` | symlink 0600 | private repo | Fallback persona files when the private checkout is unavailable |
| `~/.config/jarvis/leo/` | symlink, 0600 files | private repo | Fallback `leo` GIF directory |
| `~/.config/jarvis/kevin-dialogue.json` | 0600 | private | `{"channel": "<id-or-name>", "servers": {"jarvis": "<id-or-name>", "hevin": "<id-or-name>"}}` default destination and named server channels for `kevin-dialogue`; never committed (`--channel`/`--server`/`JARVIS_KEVIN_CHANNEL` override) |
| `~/.local/state/jarvis/kevin-dialogue-default-topic.json` | 0600 | private | `{"last": "...", "remaining": [...]}` default-topic history for repeat-free random 2010-2026 Gen Z meme topic selection |
| `~/.config/jarvis/webhooks.env` | 0600 | setup | `JARVIS_WEBHOOK_<KEY>=https://discord.com/api/webhooks/...` |
| `~/.config/jarvis/users.json` | 0600 | `jarvis users add` | `{"users":{"<userId>":{"name","notes"}},"reminder_ping_users":["<userId>"]}`; private identity file, never committed |
| `~/.local/state/jarvis/sessions.json` | 0600 | bridge | `{"<sessionKey>": {"harness","model","effort","workdir","session_id","personality","personality_version"?}}`; keys are channel/thread ids or per-task `msg:<channelId>:<messageId>` chains |
| `~/.local/state/jarvis/message-sessions.json` | 0600 | bridge | `{"<discordMessageId>": "<sessionKey>"}` mapping user and bot messages to their task session for reply-based follow-ups |
| `~/.local/state/jarvis/claude-usage-notify.json` | 0600 | `claude-usage-notify` | `{"providers": {"<provider>": {"windows": {"<windowId>": {"bucket","resetsAt","used","label"}}, "discord"?: {"channel_id","message_id"}}}}`; `discord` makes each provider one sticky Discord message edited in place |
| `~/.local/state/jarvis/approvals.json` | 0600 | bridge | `{"<id>": {"chat","prompt","created","used"}}` |
| `~/.local/state/jarvis/reminders.json` | 0600 | bridge | `{"<id>": {"chat","text","dueAt","created","target"?}}` (`target` is optional user id; absent defaults to owner) |
| `~/.local/state/jarvis/home/` | dir | launcher | neutral default workdir with a tiny `AGENTS.md` + `CLAUDE.md` |
| `~/.local/state/jarvis/memory/users/<userId>.json` | 0600 | bridge chat | private per-user memory: `facts`/`preferences` `{text}` entries, `summary`, `open_loops` |
| `~/.local/state/jarvis/memory/conversations/<userId>/<channelId>.json` | 0600 | bridge chat | private per-channel conversation: `session_id`, `status`, `turns`, `last_active`, optional `personality` / `personality_version`, last 6 `{role,text}` messages |
| `~/.local/state/jarvis/chat-home/` | dir, `AGENTS.md` 0600 | bridge chat | isolated reply workdir whose `AGENTS.md` is the JARVIS persona |
| `~/.local/state/jarvis/chat-home-me/` | dir, `AGENTS.md` 0600 | bridge chat | isolated reply workdir whose `AGENTS.md` is the private `me` persona |
| `~/.local/state/jarvis/chat-home-<personality>-<version>/` | dir, `AGENTS.md` 0600 | bridge chat | isolated reply workdir for a historical persona version (dots sanitized to `_`) |
| `~/.local/state/jarvis/chat-extract-home/` | dir | bridge chat | empty isolated workdir for stateless memory extraction |
| `~/.local/state/jarvis/chat-config/` | dir | bridge chat | empty `XDG_CONFIG_HOME` for chat subprocesses |
| `~/.local/state/jarvis/chat-images-<random>/` | dir 0700, files 0600 | bridge chat | transient downloaded direct/referenced chat images for one reply turn; removed after the reply call |
| `~/.local/state/jarvis/guild-id` | 0600 | setup | configured guild snowflake |

All override roots come from env: `JARVIS_CONFIG_DIR` (default `~/.config/jarvis`),
`JARVIS_STATE_DIR` (default `~/.local/state/jarvis`). Tests must set both to temp dirs.

Owner id: `access.json.owner`. When absent, setup seeds it from
`~/.claude/channels/discord/access.json` `allowFrom[0]`.

## Capability policies

`access.json.policies` optionally limits what a guild or channel can do.
Capabilities: `remind` (reminder commands), `commands` (other slash and `!`
commands), `agent` (normal agent replies), `approvals` (`APPROVE`/`DENY`,
`/approve`, `/deny`, approval buttons), `tweet-unfurl` (SaucyBot-style
X/Twitter link embeds), `chat` (opt-in mention chat with private memory),
`group-chat` (shared mention chat), and `twitter-cap` (per-guild message caps,
dashboards, and jump buttons). Shape:

```json
{
  "policies": {
    "guilds": { "<guildId>": { "capabilities": ["remind"] } },
    "channels": { "<channelId>": { "capabilities": ["remind", "agent"] } }
  }
}
```

Resolution precedence is channel id, thread parent channel id, guild id, then
the legacy four capabilities (`remind`, `commands`, `agent`, `approvals`) when
no policy matches (backwards-compatible); `tweet-unfurl`, `chat`,
`group-chat`, and `twitter-cap` are excluded unless a policy explicitly lists
them. An explicit policy grants exactly its listed
capabilities. Unknown capability names are ignored; an explicit empty or invalid
capability list denies everything. Threads inherit the parent channel policy. A
reminders-only guild uses `["remind"]`: `!r`/`!remind` work, while plain
messages, other commands, and approvals are ignored or refused. On startup the
bridge syncs slash commands for guilds listed under `policies.guilds`, filtered
by that guild's capabilities plus any `policies.channels` overrides belonging
to channels in that guild. Discord command registration is guild-wide, while
interaction handlers still enforce the channel-specific policy; restricted
guilds omit admin-only command visibility so the owner can see them.

## Tweet unfurl

`tweet-unfurl` is opt-in. `capabilitiesFor` returns it only when the resolved
policy explicitly lists it. A guild or channel with no policy keeps the legacy
four capabilities and excludes `tweet-unfurl`; an explicit policy grants exactly
the capabilities it names, so a policy listing only `tweet-unfurl` denies
`agent`, `commands`, `approvals`, and `remind` there, and a policy that omits
`tweet-unfurl` denies it. Enabled channels must list `tweet-unfurl` explicitly.

The feature lives in `tweet-unfurl.ts`; `bridge.ts` keeps a few hook lines. In
`messageCreate`, before the owner check, a non-owner, non-bot message in a
channel with the capability is answered once per distinct tweet in message
order and then returns. Bot-authored messages never trigger it, so a posted
`fxtwitter.com` link cannot loop. An owner message unfurls only when its
content is tweet links and whitespace; anything else keeps the normal agent
turn.

Constraints:

- The unfurl never enqueues an agent turn and does not touch the owner
  agent-turn path, `ChatQueue`, approvals, or reminders.
- Every reply is a thread reply to the source message with `allowedMentions`
  parsing nothing.
- Replies carry at most 4 embeds per message and at most 6,000 characters of
  embed content per message; a description over 4,096 characters falls back to
  the `fxtwitter.com` link reply.
- A `possibly_sensitive` tweet in a channel that is not age-restricted (thread:
  parent channel) produces no reply, as do FxEmbed errors.
- After at least one successful unfurl reply, Jarvis suppresses the source
  message's embeds with `suppressEmbeds(true)`; fetch failures, sensitive skips,
  and messages that produce no reply leave the source message untouched, and
  suppression failures are non-fatal (`tweet_suppress_failed`).
- FxEmbed is the only data source: no X credentials, no scraping, no login
  cookies.
- Non-English tweets are translated on the 1214 low path with a one-shot,
  tool-less `opencode run`; translation failures fail open to the original text.
  Non-English video and quoted-video tweets use a translated embed with the
  attached MP4 instead of the link reply; an English quote-video still links.
- A reply tweet (`replying_to_status`) also quotes the post it answers: the
  parent is fetched once through FxTwitter and rendered as
  `> **Replying to {name} (@{handle})**` with every parent line prefixed by `> `.
  The parent's media is never attached and its text is translated when not
  English. A failed parent fetch logs `tweet_reply_parent_failed`; a
  `possibly_sensitive` parent in a non-age-restricted channel logs
  `tweet_reply_parent_sensitive_skipped`; both leave the reply-only embed. A
  `tweet.quote` keeps the `Quoting` block and suppresses the parent lookup.

## Twitter message caps

`twitter-cap` is opt-in and lives in `cap.ts` plus `cap-store.ts`,
`cap-tracker.ts`, `cap-dashboard.ts`, `cap-reader.ts`, and `cap-recovery.ts`;
`bridge.ts` keeps thin hooks. When the resolved policy has the capability,
`messageCreate` counts messages in that guild's configured channel before the
owner check and before the `access.json.channels` allow-list gate; the
configured channel therefore does not need to be listed there. Only one channel
is monitored per guild. Bot messages other than Jarvis itself are counted, so
SaucyBot output participates in caps. Webhook messages are ignored.

The tracker uses `bun:sqlite` with `safeIntegers: true`, binds snowflakes as
BigInt, and exposes decimal strings at module boundaries. Counting is
idempotent per message id, rolls over at local midnight in the configured
timezone, honors per-user caps and exemptions, and suppresses messages at or
before a reset window. When a count exceeds the cap, the oldest retained
message is deleted; configured reply pairs are removed together, unpaired
messages go first, and replies from uncapped users are protected. Pair ids come
from machine-local `JARVIS_CAP_PISTOL_ID` (source poster) and
`JARVIS_CAP_SAUCY_ID` (replier); unset disables pairing. Deletions in
a channel require Manage Messages and failures log without stopping the
process. A failed database update retires that guild's controller and instructs
`/tweet_channel` repair rather than retrying forever.

A sticky `📊 Daily tweet summary` dashboard is sent and edited in the monitored
channel, with one row per personally capped user and a reader jump button when
`/tweet_reader` and `/tweet_source` are configured. Its sticky refresh is
coalesced and non-blocking: `messageCreate` notes activity and returns, and
`kick()`/`request()` drive at most one drain pass at a time. Every non-bot
message in the monitored channel kicks the dashboard, counted or not, so chat
text that is not a tweet post (including the tweet source's own replies) still
lands above the summary; this moves the summary and does not change counts. A
pass sends the newest copy below the new message before deleting the old
copies, then re-renders
once and edits the new copy with the newest counts when it already sits below
every counted message; messages that arrive after the send trigger one more
repost. Failures to delete or edit an old copy are logged and retried on the
next pass instead of stopping tracking. Jarvis's own tweet unfurl preview is not
a counted message, so after it posts in the monitored channel the unfurl path
calls `noteReplyActivity(channelId)`, which kicks the same coalesced refresh and
moves the summary below the preview pair. The first tick after startup reconciles
the channel: it adopts the newest existing dashboard as the tracked copy and
deletes older bot-authored duplicates left behind by a restart that interrupted
the send-then-record sequence (`cap: adopted existing counter ...`). Fresh sends
and edits carry
`allowedMentions: {parse: []}`. Reader state, reaction scope, history
reconciliation, and restart recovery persist per guild in
`stateDir/twitter-cap/guilds/<guildId>/data.sqlite3`; `config.json` beside it
stores the channel, cap, timezone, reader/source ids, and dashboard state, never
a token. Raw `MESSAGE_DELETE`, reaction add/remove, and reaction-clear packets
are routed through the discord.js `raw` event; the client enables the
`GuildMessageReactions` intent and Message/Reaction partials but not the
privileged `GuildMembers` intent. The reader jump rescans the newest 500
channel messages across days: it tracks tweet-link posts from the configured
source, maps bot preview replies by `reference.messageId` and ignores chat
replies from humans, counts a reader reaction on the preview as a reaction on
the link, and publishes the jump URL to the
oldest unreacted post overall (preferring its preview reply) plus, in a
`Last today` button to its left, the oldest unreacted post from the current
local day. The `Last today` button reads `Nothing today` when the backlog is
older than today.
`/tweet_source` therefore belongs on the link poster, not the preview bot.
Persisted resolved states are trusted across restarts; only unresolved ones are
re-audited, and both jump targets are revalidated on each reconciliation.

`/tweet_channel` (Manage Server), `@Jarvis channel here|#channel|id` (Manage
Server), the moderator commands `/tweet_reader`, `/tweet_source`, `/tweet_member_limit`,
`/tweet_default_limit`, `/tweet_exempt`, and `/tweet_reset` (Manage Messages or
Administrator), and member commands `/tweet_status` and `/tweet_help` all run
without the owner-only gate; `canRunCommand` maps them to `twitter-cap` and
`handleInteraction` enforces guild/channel and permission checks. A reset
creates a 30-second, one-use confirmation button owned by the invoking
moderator.

`cap-migrate.ts` imports `guild_data/<guildId>/{config.json,data.sqlite3}` from
the legacy bot read-only, strips tokens, skips existing destinations unless
`--force`, and reports `migrated|skipped|invalid` per guild.
`JARVIS_CAP_LEGACY_DIR` opts the bridge into the same import at startup.

## Mention chat

`chat` is opt-in and lives in `chat.ts`; `bridge.ts` keeps the `messageCreate`
hook. For a non-bot, non-DM message in an allowed channel whose resolved policy
has `chat`, the hook calls `chat.handle` before the owner check and returns when
it accepts the message. A message is accepted when it mentions the bot with text
(`@Jarvis hi`, `<@bot>` or `<@!bot>`) or continues an active conversation; a
bare ping is consumed without a model call. A dedicated whole-message `bye`
ends the conversation, whether pinged or, while live, unpinged. A channel
without `chat` gets no chat reply, including for the owner. The `chat`
capability is never granted to task channels.

One conversation exists per `(channel, user)`, with one conversation file under
`stateDir/memory/conversations/`. It stays active until 5 minutes idle, 40
turns, or a whole-message goodbye; while active, unpinged follow-up messages
from the same user in that channel are added and answered. After it ends, the
next message needs a ping and starts a new session.
Each turn makes two headless `opencode run` calls on ds-1214 low
(`opencode-go/deepseek-v4.1-flash#low`): a reply call that resumes the session
with `-s` while active, and a stateless extraction call after the reply posts.
Both use `--archived`, never `--auto`, deny every tool through
`OPENCODE_CONFIG_CONTENT`, and isolate config with `XDG_CONFIG_HOME=chat-config`.
`/personality <jarvis|me|leo> [version]` switches chat state between the default
JARVIS persona and the private `personality-me.md` / `personality-leo.md`
documents; the optional `version` autocompletes manual persona version tags and
omitting it selects the current latest. Historical content is read with
`git show personas/<name>/<version>:personas/<name>.md` from the private
checkout without mutating its working tree. Switching personality or version starts a fresh
session; `me` / `leo` replies run in `chat-home-me/` / `chat-home-leo/`, and
versioned replies in `chat-home-<personality>-<version>/` (dots sanitized to
`_`). The reply runs in
`chat-home/` where `AGENTS.md` is the JARVIS persona in the default mode; the
extraction runs in empty `chat-extract-home/`. The caveman skill is not loaded
for chat. Image attachments on the triggering message or its referenced message
(up to 4 images, 10 MiB each) are downloaded to a private transient directory
and passed only to the reply call with `--file`; extraction is text-only. A
failed/timed-out/empty reply sends the fixed warning
`Jarvis is unavailable right now. Please try again shortly.`; failed or invalid
extraction leaves memory unchanged.

Private memory paths and modes are in the Paths table. Entries are capped at 50
facts, 20 preferences, 5 open loops, 200 characters each, and 400 characters
for summary; memory and conversation writes are atomic 0600 temp-renames. Loads
validate schema and start fresh with a warning on drift. `users.json` supplies
speaker name/notes/owner marker and reminder pings; unknown users fall back to
their Discord username. Identity and memory must never enter the repository;
the privacy gate blocks them through private `forbidden_literal_sources` rules
and `private_user_info` (not approvable, `<private-user-info>` placeholder).
See `docs/jarvis-mention-chat.md` for the full contract.

## Channel keys

`jarvis lc tasks approvals bts pr-ready ci night-runs quota health incidents capture digest`

Webhook env name: `JARVIS_WEBHOOK_` + key upper-cased with `-` replaced by `_`
(e.g. `pr-ready` -> `JARVIS_WEBHOOK_PR_READY`).

## Defaults

The "1214" messenger is the default for every chat:
`{"harness": "opencode", "model": "opencode-go/deepseek-v4.1-flash", "effort": "low"}`.
Model aliases (in `harnesses.json`): `1214` -> `opencode-go/deepseek-v4.1-flash`,
`1214-free` -> `opencode/deepseek-v4.1-flash-free`,
`sonnet`, `opus`, `haiku` (claude), `glm` -> `zai-coding-plan/glm-5.4`.
Picking harness `claude` with no model sets `haiku` + `medium`.

## Message flow

No deterministic read-back echo is posted. Each new task message starts its
own session; a reply to one of its user or bot messages continues that session.
Bot messages use Discord reply references to the originating user message, and
message-id mappings persist in `stateDir/message-sessions.json`.

Harness turns are prompted to start their reply with a `🪨 understood:` one-line
task paraphrase. For OpenCode JSON-lines output, the bridge posts that
paraphrase as soon as the first leading `text` event arrives, before the turn
finishes; other harnesses post it after the turn. Then the bridge posts the
reply body, then a separate message containing only the session's copy-paste
resume command, which reopens the existing session at its completed turn
without sending a new prompt. Sessions queue independently, so
different tasks in one channel run in parallel while follow-ups to one session serialize.
`wsg` returns an immediate check-in with run state, queue counts, and the resume
command. Pending prompts persist in `stateDir/pending.json` and replay on
startup; the in-flight turn is not replayed.

## Harness adapter contract

Input: prompt, session_id (nullable), model, effort, workdir.
Output: reply text, session_id. Non-zero exit or timeout (default 600 s) = error reply.
Run with `cwd = workdir`, no shell (argv array), stdin closed.
Normal bridge turns always use the approved (full-permission) profile for every
harness; no approval challenge is shown.

## Operator CLI

`jarvis doctor`, `test`, `logs`, `sessions`, `approvals`, `users`, and `ping`
inspect or exercise the bridge from a terminal without Discord. `jarvis users
add <userId> <name> [--notes <text>] [--ping]` upserts the private identity
file with mode 0600; `jarvis users list [--plain]` masks ids to first 4 and
last 4 digits. `jarvis doctor` prints a `WARN` line when `users.json` is
missing or not 0600. `jarvis test` runs two
safe-profile adapter turns in a temp workdir through `probe.ts` (reusing
`buildArgv`, `buildEnv`, and `parseOutput`) and must observe the project edit
allowed (probe file created) while the probe `sudo` command is denied. The safe
probe profile never grants full-PC bypass: claude uses `--restricted` with
`acceptEdits`, and opencode allows project edits/shell while denying
`external_directory` and asking for privileged commands. `jarvis sessions --reset <chat>` rewrites
`sessions.json` with mode 0600 and warns to restart an active bridge.

## Privacy filter

`privacy-filter.py` reads text on stdin. Exit 0 = print sanitized text to stdout;
any non-zero exit or timeout = do not post. Every outbound Discord text
(bridge replies, `jarvis post`, `kevin-dialogue`) passes through it. Fail closed.
`kevin-dialogue` (`dot_local/bin/executable_kevin-dialogue`, also installed as
`personality-talk` via `dot_local/bin/symlink_personality-talk`) generates one
tool-less OpenCode JSONL call on `opendesign/deepseek-v4.1-flash-eco` (override
with `--model` or `KEVIN_DIALOGUE_MODEL`) that isolates `XDG_CONFIG_HOME`,
denies every tool, and re-injects only the selected provider block from
`~/.config/opencode/opencode.json`, picks a random built-in 2010-2026 popular Gen Z meme topic
when no topic is supplied (0600
`~/.local/state/jarvis/kevin-dialogue-default-topic.json` tracks the last pick
and remaining pool so runs differ and the list cycles only after exhaustion),
opens the first message with the largest topic heading (`# Topic: ...`), prefixes
alternating Discord markdown heading speaker labels (`## 🎩 Jarvis:`,
`## 🧢 Kevin:`, `## 🐢 Leo:`; numeric suffixes when both speakers share one
persona) above a blank line and plain message text (no `> text` quote block),
defaults to 10 messages (1-100), filters all
lines before posting, and posts with
`allowed_mentions: {"parse": []}` and HTTP 429 `retry_after` handling.

An optional leading `jarvis` address (for example `jarvis health`) is stripped
from Discord messages before command or agent handling, so it behaves the same
as the bare message (`health`).

## Slash commands

Defined in `commands.json`. Each entry registers its `name` and each `aliases`
entry as separate guild commands; the bridge maps alias -> canonical name.
Options with `"type": "user"` register as Discord USER options (type 6);
`"integer"` registers as INTEGER (type 4, optional `min_value`); `"channel"`
registers as CHANNEL (type 7, optional `channel_types`). A command may set
`default_member_permissions` to override the setup default of `"8"` for slash
visibility. Interactions must be acknowledged within 3 s and never spawn an
agent inline. Every ordinary interaction checks `user.id == owner`; others get
an ephemeral refusal. `/cap_*` commands are the exception and enforce their own
Manage Server / Manage Messages / member checks inside `cap.ts`. DM fallback:
`!<name-or-alias> [args]`. `/remind` accepts
an optional `user` option; omitted, it targets the invoking owner. `!remind`/
`!r` accepts a leading `<@userId>` mention for the same target behavior.
`/usage` (`/u`) defers its reply, then formats read-only `ai-pace --once --json`
as one horizontal line per lane (window percentages, pace/push rate, model),
an `OpenDesign` spend line, an `OpenCode Free` line with its reset time, and one
`Use now` line; a failed lookup returns an unavailable notice and logs a
warning. `/weather` (`/w`) defers its reply, fetches the public
`weather-kevinm.vercel.app/api/weather` JSON (`postal`, `hours`) for the
Scarborough default, and formats a title line, one `Now` line, and one line per
hour (clock emoji, icon, temperature, feels-like, condition, rain chance) with
optional `hours` clamped to 1-12 (default 6); `JARVIS_WEATHER_API_URL` and
`JARVIS_WEATHER_POSTAL` override the endpoint and postal code, and a failed
lookup returns an unavailable notice and logs a warning. `/version` (`/v`) returns ephemeral personality versions for all
three personas or an optional `jarvis|me|leo` name; each version is the highest
manual tag `personas/<name>/v<major>.<minor>.<patch>` in the private checkout, or
`unavailable` when no tag exists. Commits touching persona files never bump
versions automatically. `/personality` (`/p`) accepts the same optional
persona versions as a second autocomplete option, persists
`personality_version` in sessions, bindings, `/status`, and chat/group
conversations, resets sessions on version change, and `/default` clears it to
the latest `jarvis`. `kevin-dialogue` accepts `--personality-1`/`--p1`,
`--personality-2`/`--p2`, `--version-1`/`--v1`, and `--version-2`/`--v2`
(default both `me` latest tagged version, falling back to the checkout file
when no tag exists; legacy `--persona` / `JARVIS_ME_PERSONA_FILE` override
applies to both speakers) and includes the chosen personalities and
versions in `--json` output; omitted topics default to a random built-in
well-known 2010-2026 popular Gen Z meme topic, avoiding repeats until the
list is exhausted.
`--server <name>` selects the destination channel from the private
`kevin-dialogue.json` `servers` map (for example `jarvis` or `hevin`), ahead of
`JARVIS_KEVIN_CHANNEL`/`channel` and behind an explicit `--channel`; `--json`
reports the selected `server` name.
