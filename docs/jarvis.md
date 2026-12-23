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
   units (`jarvis-bridge.service`, `jarvis-watchdog.service`,
   `jarvis-watchdog.timer`), reload systemd, enable the bridge and watchdog
   timer on login, enable linger, and start or restart the bridge. No `sudo`
   needed. `--check` validates without changes.
3. Run `jarvis setup`.
4. Add the owner and ping identities to the private users file, for example
   `jarvis users add <userId> "<name>" --notes "<short note>" --ping`. It
   writes `~/.config/jarvis/users.json` (0600) and feeds chat identity and
   reminder pings; keep real IDs out of the repository.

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
acknowledged within 3 seconds and never spawn an agent inline. Every ordinary
interaction checks `user.id == owner`; anyone else gets an ephemeral refusal.
`/tweet_*` commands are the exception: they use the `twitter-cap` capability's
server/channel permissions instead (see [Twitter message caps](#twitter-message-caps)).

| Command | Alias | Argument | Notes |
|---|---|---|---|
| `/harness` | `/h` | `opencode\|claude` | Setting claude with no model picks haiku medium |
| `/model` | `/m` | model id or alias | Autocomplete lists short aliases (`1214`, `1214-free`, `glm`, ...) and real ids; picking a Claude model switches harness to claude, anything else to opencode |
| `/effort` | `/e` | `low\|medium\|high` | |
| `/personality` | `/p` | `jarvis\|me\|leo` [version] | Switch mention/group chat persona; optional `version` autocompletes manual persona version tags from the private checkout (`JARVIS_PERSONALITIES_DIR`) and omitting it selects the current latest |
| `/default` | `/d` | none | Reset chat to the 1214 messenger default, including personality `jarvis` |
| `/new` | `/n` | none | Start a fresh session |
| `/cd` | `/c` | directory | Autocomplete `~/coding/*`, `~/linux-config` (25 choices, filtered) |
| `/status` | `/s` | none | Ephemeral chat state |
| `/version` | `/v` | optional `jarvis\|me\|leo` | Ephemeral latest manual personality version tag(s) (`personas/<name>/v<major>.<minor>.<patch>`) or `unavailable` when no tag exists |
| `/bind` | `/b` | none | Save current state as this channel's default |
| `/approve` | `/a` | approval id | Approve/Deny buttons also work |
| `/deny` | `/x` | approval id | |
| `/usage` | `/u` | none | Deferred read-only reply with one horizontal quota line per lane from `ai-pace --once --json` (window percentages, pace/push rate, model) plus an `OpenCode Free` line and one `Use now` line |
| `/weather` | `/w` | optional `hours` | Deferred reply from `https://weather-kevinm.vercel.app/api/weather`: title, `Now` line, and one line per hour; `hours` is clamped to 1-12 (default 6), `JARVIS_WEATHER_API_URL`/`JARVIS_WEATHER_POSTAL` override the endpoint and postal code |
| `/remind` | `/r` | description, when, optional user | `12h`, `15m`, `2d`, or military time `17:30`, `17.30`, `1730`; optional user target defaults to self; same chat, 0600 `reminders.json` |
| `/tweet_channel` | none | channel | Set the server's monitored tweet channel (Manage Server) |
| `/tweet_reader` | none | optional user | Moderator (Manage Messages) choice for the direct jump button |
| `/tweet_source` | none | optional user | Moderator choice for the unreacted jump source |
| `/tweet_member_limit` | none | user, limit | Moderator personal daily cap; positive integer |
| `/tweet_default_limit` | none | limit | Moderator default daily cap for the channel |
| `/tweet_exempt` | none | user | Moderator exemption from all tweet caps |
| `/tweet_status` | none | optional user | Members may check themselves; moderators may check others |
| `/tweet_reset` | none | optional user | Moderator reset with confirmation buttons; blank resets everyone |
| `/tweet_help` | none | none | Explain caps, commands, and random replacement |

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
`remind`, `commands`, `agent`, `approvals`, `tweet-unfurl`, `chat`,
`group-chat`, and `twitter-cap`. Example
reminders-only guild (for example `hevin`, guild `430798446723727367`):

```json
"policies": {
  "guilds": {
    "430798446723727367": { "capabilities": ["remind"] }
  }
}
```

Channel policies override guild policies, threads inherit the parent channel
policy, and an explicit policy grants exactly its listed capabilities. A guild
or channel with no policy keeps the legacy four capabilities (`remind`,
`commands`, `agent`, `approvals`) and excludes `tweet-unfurl`, `chat`,
`group-chat`, and `twitter-cap` until a policy lists them. Unknown capability names are ignored; an empty capability
list denies everything. In a reminders-only guild the owner can use `!r`/`!remind` and
`/remind`; on start the bridge syncs each policy guild's slash commands from its
capabilities plus any channel-policy overrides for channels in that guild
(Discord registration is guild-wide; channel handlers still enforce the channel
policy). A reminders-only guild with no channel command override gets only
`remind`/`r`, without admin-only visibility. Plain messages and other commands get no agent turn, approval, or
PC control. The PC `Jarvis` guild (`1582831201968980202`) is controlled by its
configured policy: it keeps full control over the capabilities listed there and
gains `tweet-unfurl`, `chat`, `group-chat`, or `twitter-cap` only if its policy
explicitly lists them. If a policy lists both `chat` and `group-chat`,
`group-chat` takes precedence and the bridge logs one warning at startup.


## Tweet unfurling

In channels granted the `tweet-unfurl` capability, a posted X/Twitter status
link gets a Jarvis reply that reproduces SaucyBot's FxTwitter embeds, plus an
English translation inside the embed when the tweet is not in English. The
reply never starts an agent turn. It is opt-in per channel: `capabilitiesFor`
returns `tweet-unfurl` only when the resolved policy explicitly lists it, and a
channel with no policy keeps only the legacy four capabilities.

**Link patterns.** A message matches
`https?://(www\.|mobile\.)?(twitter|x|nitter)\.(com|net)/<user>/status/<id>`,
ignoring optional `/video/N`, `/photo/N`, and `/<lang>` suffixes. Each distinct
tweet in a message is answered once, in message order.

**What Jarvis replies with:**

| Tweet content | Reply |
|---|---|
| English video or gif | One text message, `https://fxtwitter.com/<user>/status/<id>`; Discord renders the playable video, text, and stats |
| Photos only | One embed per photo, at most 4 embeds per message, so 8 photos become 2 replies |
| No media, quoted tweet has an English video or gif | The link reply above |
| No media, quoted tweet has photos | Photo embeds built from the quoted tweet |
| No media in either tweet | One embed of the same shape without an image |

**Embeds.** Each photo embed links to the tweet, uses color `#1DA1F2` and the
tweet timestamp, and carries an author line `"{name} (@{screen_name})"` with the
avatar as icon and a link to the profile, four inline fields (Replies,
Retweets, Likes, Views), the photo URL with `name=orig`, and a `Twitter` footer
with SaucyBot's Twitter icon. Description text linkifies `@mentions` and
`#hashtags` to `twitter.com` URLs, then escapes Discord markdown. With a quoted
tweet the description gains a blank line, `> **Quoting {name} (@{handle})**`,
and the quoted text with every line prefixed by `> `. A description over 4,096
characters falls back to the link reply; a message whose embeds would exceed
6,000 characters in total uses fewer embeds per message.

**Replies.** A posted link to a reply (a comment on another tweet) also quotes
the post it answers: the description gains a blank line,
`> **Replying to {name} (@{handle})**`, and the parent text with every line
prefixed by `> `, so the comment reads in context like a quote tweet. The
parent is fetched once through FxTwitter, translated inside the block when it
is not English, and its media is never attached. A failed, private, deleted, or
`possibly_sensitive` parent in a non-age-restricted channel leaves the
reply-only embed and logs `tweet_reply_parent_failed` or
`tweet_reply_parent_sensitive_skipped`. An actual quote tweet keeps the
`Quoting` block and skips the parent lookup.

**Safety and replies.** When `possibly_sensitive` is true and the channel is not
age-restricted (a thread checks its parent), Jarvis sends nothing. Every reply is
a thread reply to the original message with `allowedMentions` parsing nothing, so
it never pings the replied user.

**Original message embeds.** After at least one unfurl reply is sent
successfully, Jarvis calls `suppressEmbeds(true)` on the source message so
Discord's native link preview does not sit beside Jarvis's reply. Fetch failures,
sensitive skips, disabled channels, and owner messages that stay agent turns
leave the source message untouched. If suppression fails (for example the bot
lacks `Manage Messages`, or the message was deleted), Jarvis logs
`tweet_suppress_failed` and keeps the reply.

**Data source.** FxEmbed is the only tweet source:
`GET https://api.fxtwitter.com/<user>/status/<id>`, with an identifying
`User-Agent`, a content-type check before parsing, a 15 s timeout, 3 attempts,
and an in-memory cache. Jarvis holds no X credentials and does no scraping or
logged-in cookie use. JSON `code` values `401` (`PRIVATE_TWEET`), `404`
(`NOT_FOUND`), and `500` (`API_FAIL`), and HTML error bodies, produce no reply.

**Translation.** When `tweet.lang` is present and is neither `en` nor `und`,
Jarvis translates into English on the 1214 low path: a one-shot `opencode run`
with `--archived` and no tools, whose prompt holds only the instruction and the
tweet text, with a 30 s timeout. The embed shows the translation in place of the
original under one italic first line `Translated from {Language}`, using the
English language name from `Intl.DisplayNames`; quoted text follows the same
rule when `quote.lang` is not English. Translation fails open: a timeout, a
privacy-filter block, or a model error sends the embed with the original text
and logs `translation_failed`. Translation output passes `safeOutbound` before
it enters an embed, and translations are cached by tweet ID for the life of the
process.

A non-English video tweet, or a tweet quoting a video where either text is
non-English, cannot use the link reply because Discord renders the unfurl text
without the translation. Jarvis builds the translated embed instead and
attaches the largest MP4 variant of the main or quoted video whose size fits the
guild's boost tier:

| Boost tier | Upload limit |
|---|---|
| 0, 1 | 10 MB |
| 2 | 50 MB |
| 3 | 100 MB |

When no variant fits, Jarvis replies with
`https://fxtwitter.com/<user>/status/<id>/en` and logs `translation_fallback`.

**Who gets unfurled.** A non-owner, non-bot message in an enabled channel gets
the unfurl reply and no agent turn; other non-owner messages stay ignored. A
bot-authored message never triggers a reply, so a posted `fxtwitter.com` link
cannot loop. The owner gets an unfurl only when the message content is tweet
links and whitespace and nothing else; any other owner message keeps today's
agent turn, which still needs the `agent` capability.

### Enabling a channel

1. Add the channel ID to `channels` in `~/.config/jarvis/access.json`.
2. Add a channel policy under `policies.channels` whose `capabilities` contains
   only `tweet-unfurl`:

   ```json
   "policies": {
     "channels": {
       "1555750085101494272": { "capabilities": ["tweet-unfurl"] }
     }
   }
   ```

3. Run `refresh-config` (`rf`), then `jarvis restart`.

An explicit capability list grants exactly the capabilities it names, so a
policy that omits `tweet-unfurl` denies it, and a policy containing only
`tweet-unfurl` denies `agent`, `commands`, `approvals`, and `remind` in that
channel. A channel with no policy keeps the legacy four capabilities and
excludes `tweet-unfurl`; enabled channels must list `tweet-unfurl` explicitly.
The `access.json` edit is machine-local: `~/.config/jarvis` is not part of this
repo, so the change is never committed.

### Known risks

- Translation depends on the 1214 low path; provider failures and 30 s timeouts
  fail open to the original text.
- FxEmbed availability and rate limits are outside Jarvis control; failures
  produce no reply.
- Video uploads can fail when no MP4 variant fits the boost tier or the upload
  itself fails; the `/en` link is the fallback.
- The privacy filter can block a translation, which falls back to the original.
- Tweet and translation caches live per process, so a restart refetches.
- NSFW handling relies on the Discord channel's age-restriction flag.
- Suppressing the source message's native embed requires the bot to have
  `Manage Messages` in that channel; a permission failure logs
  `tweet_suppress_failed` and leaves the reply in place.

## Twitter message caps

`twitter-cap` is opt-in per guild or channel and replaces the standalone
`twitter-cap-bot` inside Jarvis. It counts messages in one configured channel
per server, enforces a daily cap with local-midnight rollover, deletes the
oldest tracked messages when a cap is exceeded, and keeps a sticky "📊 Daily
tweet summary" dashboard. Personal caps, exemptions, resets, reader/source jump
state, reaction tracking, history reconciliation, restart recovery, and
Pistol/Saucy reply-pair cleanup behave like the Python bot. Each bridge restart
also repairs duplicate dashboards: the newest summary is adopted and older
copies are deleted.

**Enable it.** Add `twitter-cap` to a guild or channel policy in
`~/.config/jarvis/access.json`:

```json
"policies": {
  "channels": {
    "1555750085101494272": { "capabilities": ["twitter-cap"] }
  }
}
```

Then configure the monitored channel once per server with `/tweet_channel`
(channel option, Manage Server required) or by posting
`@Jarvis channel here`, `@Jarvis channel #channel`, or
`@Jarvis channel <id>` in the server. The monitored channel itself does not
need to be in `access.json.channels`.

**Permissions.** The bot needs View Channel, Send Messages, Read Message
History, and Manage Messages in the monitored channel. `/tweet_reader`,
`/tweet_source`, `/tweet_member_limit`, `/tweet_default_limit`, `/tweet_exempt`, and `/tweet_reset`
require Manage Messages or Administrator; `/tweet_channel` requires Manage
Server or Administrator; `/tweet_status` and `/tweet_help` are available to
members. Discord's command visibility uses matching default permissions, but
the runtime checks are authoritative.

Reply-pair cleanup is configured with machine-local bridge environment values,
never committed: `JARVIS_CAP_PISTOL_ID` is the source poster and
`JARVIS_CAP_SAUCY_ID` is the bot that replies to it. When both are set, deleting
either side of a recorded reply pair removes both; when unset, pairing is
disabled and ordinary per-user cleanup still applies.

**Unreacted jump.** `/tweet_source` must name the member or bot that posts the
tweet links (Pistol); the preview replier (SaucyBot/Jarvis) is detected from
replies. The jump button scans the newest 500 channel messages across days,
tracks link posts by that source, and treats a `/tweet_reader` reaction on the
preview reply as a reaction on the link. It targets the oldest unreacted post —
even from a previous day — and jumps to that post's preview reply when one
exists. A `Last today` button to its left targets the oldest unreacted post
from the current local day and reads `Nothing today` when only the older backlog
is left; the backlog button reads `Last overall`. Resolved reaction states
persist across midnight and restarts; both targets are revalidated every minute,
and each button reads `Jump temporarily unavailable` only while a scan is
incomplete or failing.

**Files.** State lives under
`~/.local/state/jarvis/twitter-cap/guilds/<guildId>/config.json` and
`data.sqlite3` (0600; `JARVIS_STATE_DIR` overrides the root). Configs store
the channel, default cap, timezone, reader/source ids, and dashboard state but
never a Discord token. A failed database update retires that guild's tracking
and logs a repair hint instead of retrying in a loop.

**Cutover from the Python bot.** Stop `twitter-cap-bot.service` before enabling
Jarvis caps so only one bot enforces them, then import the existing guild data
without modifying it:

```bash
cd ~/linux-config/dot_local/share/jarvis
bun cap-migrate.ts --from ~/coding/twitter-cap-bot
```

The command reads `guild_data/<guildId>/{config.json,data.sqlite3}`, writes
copies under `~/.local/state/jarvis/twitter-cap/guilds/`, strips legacy bot
tokens, and skips destination guilds that already exist unless `--force` is
passed. `--json` prints machine-readable results. Setting
`JARVIS_CAP_LEGACY_DIR=~/coding/twitter-cap-bot` on the bridge opts into the
same migration at startup. After enabling the policy, restart
`jarvis-bridge.service` and verify `/tweet_status`; rollback is removing
`twitter-cap` from the policy, restarting the bridge, and re-enabling the Python
service.

## Mention chat

In a channel whose policy explicitly lists `chat`, pinging Jarvis with a greeting
(`@Jarvis hi`) starts a private per-user conversation in the configured chat
persona, and `<@botId> bye` (or, while live, whole-message `bye`) ends it. While the
conversation is live (5-minute idle gap, 40-turn cap), the same user's
follow-up messages in that channel are answered without a ping; after goodbye
or idle expiry a new ping is needed. Bare pings, DMs, bot authors, and
channels without `chat` are ignored. One conversation exists per
`(channel, user)`. Each turn
makes two headless OpenCode calls on ds-1214 low (`--archived`, every tool
denied, empty isolated `XDG_CONFIG_HOME`, persona installed as the chat home's
`AGENTS.md`): a reply call that resumes the session while active, then a
stateless memory-extraction call after the reply posts. The caveman skill is
not loaded for chat, and task channels never get the `chat` capability. A
failed reply sends a fixed unavailable warning; extraction failures leave
memory unchanged.

`/personality <jarvis|me|leo> [version]` switches the chat persona between the
default `jarvis` persona and the private `me` / `leo` personas; the optional
`version` autocompletes tagged persona versions and omitting it selects the
current latest file. Switching personality or version starts a fresh reply
session, and group chat honors the selected personality and version too. If a
private persona file is missing or empty, `/personality me|leo` returns an
unavailable error and leaves state unchanged; an unknown or unavailable version
likewise errors without changing state.

All three personalities and the optional `leo` GIFs live in the private
personalities checkout at `~/coding/jarvis-personalities` (override with
`JARVIS_PERSONALITIES_DIR`): `personas/{jarvis,me,leo}.md` and
`assets/leo/{thinking,speaking}.gif`. The bridge and `kevin-dialogue` load from
that checkout first, then fall back to `~/.config/jarvis/personality-<name>.md`
or `~/.config/jarvis/leo/`; `JARVIS_PERSONA_FILE`,
`JARVIS_ME_PERSONA_FILE`, `JARVIS_LEO_PERSONA_FILE`, and `JARVIS_LEO_ASSET_DIR`
override individual paths. While a `leo` turn runs, the bot posts a placeholder
message with `thinking.gif`, deletes it after the reply, and attaches
`speaking.gif` to the reply when present; missing GIFs mean plain text replies.

Personality versions are patch-incrementing Git tags in the private checkout,
named `personas/<name>/v<major>.<minor>.<patch>`. Every change to
`personas/<name>.md` bumps the patch by one and tags that exact commit, so any
change can be reverted; `~/coding/jarvis-personalities/scripts/persona-version.sh`
(`show`, `bump`, `set`, `restore`, `tag`, `check`) keeps the `**Version:**` line
in the file and the tag in sync, while major/minor move only when raised by hand.
`/version` (`/v`) shows the highest tag for each persona, or `unavailable`
when no tag exists; `/version <jarvis|me|leo>` shows one. `/personality
<name> <version>` swaps to the persona content at that tag
(`git show personas/<name>/<version>:personas/<name>.md`) without touching the
private working tree, and `/personality <name>` restores the current latest
file. The selected `personality` and optional `personality_version` persist in
sessions, channel bindings, `/status` output, and chat/group conversations,
and reset to `jarvis` latest by `/default`. Missing git history reports
`unavailable`. The `/version` reply is ephemeral like `/status`.

User identity lives in private `~/.config/jarvis/users.json` (0600), managed
with `jarvis users add <userId> <name> [--notes <text>] [--ping]` and listed
with masked IDs by `jarvis users list`. Memory lives outside the repository
under `~/.local/state/jarvis/memory/users/` and
`~/.local/state/jarvis/memory/conversations/`, with 0600 atomic writes; the
privacy gate blocks identity and memory literals from entering Git. Channel
policy example, storage details, limits, rollback, and tests are in
[Jarvis mention chat with private memory](jarvis-mention-chat.md). For one
shared conversation per opted-in channel, with per-speaker extraction, shared
participant memories, and participant-only mention allowlists, see
[Jarvis group chat](jarvis-group-chat.md).

### Persona dialogue poster

`kevin-dialogue [--personality-1 P1] [--version-1 V1] [--personality-2 P2]
[--version-2 V2] [--messages N] [--topic TOPIC ...] [TOPIC ...]` generates a
bounded Discord back-and-forth between two selectable personalities and posts
the lines in order. `personality-talk` is an alias for `kevin-dialogue`. `--p1`/`--p2` accept `jarvis`, `me`, or `leo`
(default `me`), and `--v1`/`--v2` accept a tagged persona version such as
`v1.0.0` (default latest tagged version; personas without tags fall back to
the checkout file); each speaker gets their own voice notes. The
legacy `--persona`/`JARVIS_ME_PERSONA_FILE` file override applies to both
speakers. Odd messages use speaker 1's persona label and even messages speaker 2's, with
numeric suffixes when both label names match;
`--messages` defaults to 10 and accepts 1-100. The single tool-less OpenCode
call uses `opendesign/deepseek-v4.1-flash-eco` unless `--model` or
`KEVIN_DIALOGUE_MODEL` overrides it. That run isolates `XDG_CONFIG_HOME` and
denies every tool, but it re-injects the selected provider's own `provider`
block from `~/.config/opencode/opencode.json`, because a custom provider such
as `opendesign` has no route without it. Topics may be positional or
repeated with `--topic`/`-t`; when omitted, `kevin-dialogue` picks a random
well-known 2010-2026 popular Gen Z meme topic from a built-in list, tracking used topics in 0600
`~/.local/state/jarvis/kevin-dialogue-default-topic.json` so consecutive runs
differ and the list does not repeat until exhausted. The first Discord message
opens with the largest topic heading (`# Topic: ...`), and each message formats the
selected persona name plus a per-persona identity emoji as a heading
(`## 🎩 Jarvis:`, `## 🧢 Kevin:`, `## 🐢 Leo:`) above a
blank line and the plain message text (no quote block), adding numeric suffixes
(`## 🎩 Jarvis 1:`, `## 🧢 Kevin 2:`, ...) when both speakers share one persona.
`--plain` omits the identity emoji so output stays ASCII. The emoji values are
placeholders in `PERSONALITY_EMOJIS` at the top of `kevin-dialogue` until Kevin
picks final ones.
The generator is one
tool-less `opencode run` call, and every line passes through
`privacy-filter.py` before display or posting.

The destination comes from `--channel`, `--server`, `JARVIS_KEVIN_CHANNEL`, or
private `~/.config/jarvis/kevin-dialogue.json`
(`{"channel": "<id-or-name>", "servers": {"jarvis": "<id-or-name>", "hevin": "<id-or-name>"}}`,
0600); a numeric value is a channel id and a name must match one channel across
the bot's guilds. `--server` selects an entry from the private `servers` map
(case-insensitive name match; an unknown or unconfigured name fails with the
configured server list), while `--channel` overrides it. Posting uses the bot
token from `DISCORD_BOT_TOKEN` or `~/.config/jarvis/.env`, disables mention
parsing, waits 1.5 s between messages by default (`--delay`), and retries HTTP
429 using `retry_after`. `--dry-run` prints without needing a token or channel,
`--json` emits machine-readable stdout including `personality_1`, `version_1`,
`personality_2`, `version_2`, and the selected `server` name (or `null`),
`--plain` uses ASCII output, and `--quiet` suppresses stderr progress. Progress
goes to stderr with periodic elapsed lines for slow runs. Exit codes: 0 ok,
1 runtime error, 2 usage error, 4 privacy-filter block.

## `jarvis` CLI

| Subcommand | What it does |
|---|---|
| `jarvis start` | Starts the bridge service and clears the watchdog hold marker; refuses if `fm-firstmate-channels` is running. The unit's `jarvis bridge` command also installs `node_modules` when missing |
| `jarvis stop` | Stops the bridge service and writes `watchdog-hold` so the watchdog does not restart it |
| `jarvis restart` | Restarts the bridge service and clears the watchdog hold marker |
| `jarvis watchdog [--dry-run] [--plain]` | Liveness check for `jarvis-watchdog.timer`: starts the bridge when inactive, restarts it when the heartbeat is missing, stale (> 150s), from a different PID, or the gateway stays non-READY for two consecutive runs; posts a line to `#health` when it acts; skips while `watchdog-hold` exists |
| `jarvis status` | Shows bridge and old-plugin service status |
| `jarvis setup [--guild <id>] [--dry-run]` | Idempotent Discord server and config setup |
| `jarvis post <key> [--ping]` | Posts stdin to a webhook channel by channel key (e.g. `quota`), after the privacy filter |
| `jarvis bridge` | Runs the bridge foreground process (used by the service) |
| `jarvis doctor [--plain]` | One-shot health table: token file/mode, owner, guild id, users file/mode, service, legacy plugin, `bun`/`opencode`/`claude`, privacy filter, GET-only webhook checks, and recent journal online line; exits nonzero on failures (missing or non-0600 `users.json` prints a `WARN` line) |
| `jarvis healthcheck` | Runs `doctor`; silent and exit 0 when healthy, otherwise posts the `FAIL` lines plus an owner ping to the server `#health` webhook and exits 1. Run daily at 16:00 America/Toronto by `jarvis-healthcheck.timer` (enable with `systemctl --user enable --now jarvis-healthcheck.timer`); replaces the retired Firstmate `fm-discord-healthcheck.timer` owner DM |
| `jarvis test [opencode\|claude] [--plain]` | Live adapter round-trip without Discord: two scoped-profile turns with session resume, allowed probe-file creation, and denied probe `sudo`; progress goes to stderr |
| `jarvis logs [-f] [--plain]` | Wraps `journalctl --user -u jarvis-bridge.service`; `-f` follows |
| `jarvis sessions [--reset <chat>] [--plain]` | Lists saved sessions from `sessions.json`; `--reset` removes one chat (0600) and warns when the active bridge needs a restart |
| `jarvis approvals [--plain]` | Lists approval ids with derived `pending`/`used`/`expired` status (24 h TTL), chat, created time, and prompt |
| `jarvis ping <key> [--plain]` | Sends a test line to a webhook channel through the privacy-filtered `post` path |
| `jarvis users add <userId> <name> [--notes <text>] [--ping]` | Upserts a private user in `users.json` (id 5-25 digits, name 1-32 chars, notes up to 120), atomic 0600 write; `--ping` adds the id to reminder pings |
| `jarvis users list [--plain]` | Lists configured users with masked ids (first 4 and last 4 digits), notes, and ping status |

All operator commands support `--plain` (ASCII, no color, no emoji). Default
output uses an emoji-headed view with aligned columns; ANSI color appears only
on a TTY and is disabled by `NO_COLOR`. `jarvis test` invokes
`dot_local/share/jarvis/probe.ts`, which reuses `buildArgv`, `buildEnv`, and
`parseOutput` from `bridge.ts` in an isolated temp workdir.

## Bridge liveness

The bridge survives both reboots and crashes:

- `jarvis-bridge.service` is enabled into `default.target` and `loginctl
  enable-linger` keeps the user manager (and therefore the bridge) running
  without an interactive login.
- `Restart=always` with `RestartSec=10` and `StartLimitIntervalSec=0` means a
  crash, a `SIGKILL`, and a clean exit all come back, and systemd never gives up.
- `jarvis-watchdog.timer` (every 2 minutes, repo-managed via
  `scripts/executable_setup-jarvis-systemd`) runs `jarvis watchdog`. The bridge
  refreshes `bridge-heartbeat.json` every 30 seconds; if the file is missing,
  stale for more than 150 seconds, carries a different PID, or the gateway stays
  non-READY across two checks, the watchdog restarts the unit and posts a line
  to `#health`. Missing/stale beats catch a wedged event loop, which is the
  case `Restart=` alone cannot see.
- `jarvis stop` is intentional and respected: it writes
  `~/.local/state/jarvis/watchdog-hold`, and `jarvis watchdog` exits without
  acting while that file exists. `jarvis start` and `jarvis restart` clear it.
- Transient systemd states (`activating`, `deactivating`, `reloading`,
  `refreshing`) are skipped, so an in-flight restart never causes a spurious
  start, restart, or `#health` post.
- Overrides for debugging: `JARVIS_WATCHDOG_STALE_SECONDS` (default 150) and
  `JARVIS_WATCHDOG_GRACE_SECONDS` (default 180); `jarvis watchdog --dry-run`
  reports the decision without changing the unit.
- The daily 16:00 `jarvis healthcheck` stays report-only (posts `FAIL` lines plus
  an owner ping); recovery is the watchdog's job.

## Files

All config lives under `JARVIS_CONFIG_DIR` (default `~/.config/jarvis`) and
state under `JARVIS_STATE_DIR` (default `~/.local/state/jarvis`). Tests set both
to temp directories.

| Path | Mode | Owner | Content |
|---|---|---|---|
| `~/.config/jarvis/.env` | 0600 | launcher | `DISCORD_BOT_TOKEN=...`, copied once from `~/.claude/channels/discord/.env` |
| `~/.config/jarvis/access.json` | 0600 | setup | `{"owner": "<userId>", "channels": ["<channelId>", ...], "policies": {"guilds": {"<guildId>": {"capabilities": [...]}}}}` |
| `~/.config/jarvis/channels.json` | 0600 | setup, `/bind` | `{"<channelId>": {"key", "harness", "model", "effort", "workdir", "personality", "personality_version"?}}` |
| `~/coding/jarvis-personalities/personas/` | 0600 files | private repo | Default source for the three chat personas (`JARVIS_PERSONALITIES_DIR` overrides; individual `JARVIS_*_PERSONA_FILE` vars override one file) |
| `~/coding/jarvis-personalities/assets/leo/` | 0600 files | private repo | Optional `leo` state GIFs (`JARVIS_LEO_ASSET_DIR` overrides) |
| `~/.config/jarvis/personality-{jarvis,me,leo}.md` | symlink 0600 | private repo | Fallback persona paths when the private checkout is unavailable |
| `~/.config/jarvis/leo/` | symlink, 0600 files | private repo | Fallback `leo` GIF directory |
| `~/.config/jarvis/kevin-dialogue.json` | 0600 | private | `{"channel": "<id-or-name>", "servers": {"jarvis": "<id-or-name>", "hevin": "<id-or-name>"}}` default destination and named server channels for `kevin-dialogue`; never committed (`--channel`/`--server`/`JARVIS_KEVIN_CHANNEL` override) |
| `~/.local/state/jarvis/kevin-dialogue-default-topic.json` | 0600 | private | `{"last": "...", "remaining": [...]}` default-topic history for repeat-free random 2010-2026 Gen Z meme topic selection |
| `~/.config/jarvis/webhooks.env` | 0600 | setup | `JARVIS_WEBHOOK_<KEY>=https://discord.com/api/webhooks/...` |
| `~/.config/jarvis/users.json` | 0600 | `jarvis users add` | `{"users":{"<userId>":{"name","notes"}},"reminder_ping_users":["<userId>"]}`; private identity data, never committed |
| `~/.local/state/jarvis/sessions.json` | 0600 | bridge | `{"<sessionKey>": {"harness","model","effort","workdir","session_id","personality","personality_version"?}}`; channel/thread ids or per-task `msg:<channelId>:<messageId>` chains |
| `~/.local/state/jarvis/message-sessions.json` | 0600 | bridge | `{"<discordMessageId>": "<sessionKey>"}` for reply-based continuation of a task session |
| `~/.local/state/jarvis/approvals.json` | 0600 | bridge | `{"<id>": {"chat","prompt","created","used"}}` |
| `~/.local/state/jarvis/reminders.json` | 0600 | bridge | `{"<id>": {"chat","text","dueAt","created","target"?}}` |
| `~/.local/state/jarvis/twitter-cap/guilds/<guildId>/config.json` | 0600 | bridge twitter-cap | Monitored channel, default cap, timezone, reader/source ids, dashboard state; no token |
| `~/.local/state/jarvis/twitter-cap/guilds/<guildId>/data.sqlite3` | 0600 | bridge twitter-cap | Counting events, caps, exemptions, resets, pairs, and reader state |
| `~/.local/state/jarvis/pending.json` | 0600 | bridge | Queued and in-flight prompts waiting for a turn; replayed on restart |
| `~/.local/state/jarvis/bridge-heartbeat.json` | 0600 | bridge | `{"pid", "updated_at", "gateway_status", "ping_ms"}` refreshed every 30s; `jarvis watchdog` treats a missing, stale (>150s), or foreign-PID file as a dead bridge |
| `~/.local/state/jarvis/jarvis-watchdog.json` | 0600 | `jarvis watchdog` | `{"nonready": <n>}` consecutive non-READY gateway runs, used to restart a bridge whose gateway died without wedging the event loop |
| `~/.local/state/jarvis/watchdog-hold` | 0600 | `jarvis stop` | Intentional-stop marker; watchdog skips while it exists, `jarvis start`/`restart` remove it |
| `~/.local/state/jarvis/home/` | dir | launcher | Neutral default workdir with tiny `AGENTS.md` + `CLAUDE.md` seeding the `caveman` and `discord-output` skills |
| `~/.local/state/jarvis/guild-id` | 0600 | setup | Configured guild snowflake |
| `~/.local/state/jarvis/memory/users/<userId>.json` | 0600 | bridge chat | Private per-user facts, preferences, summary, and open threads; never committed |
| `~/.local/state/jarvis/memory/conversations/<userId>/<channelId>.json` | 0600 | bridge chat | Private conversation session, status, turns, personality, optional personality_version, and last 6 messages; never committed |
| `~/.local/state/jarvis/memory/conversations/group/<channelId>.json` | 0600 | bridge group-chat | Shared group session, status, turns, personality, optional personality_version, participants (up to 25), and last 6 speaker-labeled messages; never committed |
| `~/.local/state/jarvis/chat-home/` | dir, `AGENTS.md` 0600 | bridge chat | Isolated reply workdir with the installed JARVIS persona `AGENTS.md` |
| `~/.local/state/jarvis/chat-home-me/` | dir, `AGENTS.md` 0600 | bridge chat | Isolated reply workdir with the private `me` persona `AGENTS.md` |
| `~/.local/state/jarvis/chat-home-<personality>-<version>/` | dir, `AGENTS.md` 0600 | bridge chat | Isolated reply workdir for a historical persona version (dots sanitized to `_` in the directory name) |
| `~/.local/state/jarvis/chat-extract-home/` | dir | bridge chat | Empty isolated workdir for stateless memory extraction |
| `~/.local/state/jarvis/chat-config/` | dir | bridge chat | Empty `XDG_CONFIG_HOME` for chat subprocesses |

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
(Claude, Codex, Z.ai, OpenCode Go, Cursor, Antigravity, and any other provider
with usage windows) and posts to the channel in
`~/.config/jarvis/claude-usage-notify.json` (`{"channelId": "..."}`) using the
bot token. For each provider it announces the first reading, each new reset
window with prior usage, and every 10% used crossing (10, 20, ..., 100) across
every quota window, including session, week, month, rolling, and long windows.
The window that crossed the 10% boundary is shown first with its full row
bolded with the crossed step and the jump (`hit 70% · 62% → 72% (+10%)`).
Each provider keeps one sticky Discord message: the first push posts it, later
pushes edit the same message through the stored `discord.message_id`, and a
deleted (404) message becomes a fresh post with the new ID. The header carries
ai-pace's push rate for that provider's lane
(`📊 **Codex usage** · baseline · push 10x`, omitted when the lane is missing);
blocks longer than 2000 characters post as fresh chunks and drop the sticky ID.
Notifications include only the
provider usage rows (changed/current windows) plus one `👉 **Use now:**` line
naming the next lane/model to push from `ai-pace --once --json` (expiring
first, otherwise slowest burn, skipping throttled lanes; usable free pool
wins; Antigravity uses `gemini-helium-low`) with its lowest remaining window labeled `% left` and ai-pace's pace
advice such as `push 10x` or `on pace 0.9x · hold`; when the usable free pool
wins, the line reads `ds-1214-free · OpenCode Free (24h open · push)`. Failed
`ai-pace` lookups omit the line. Idle windows whose `resetsAt` is missing, and bare
resets from 0% used, update state silently instead of alerting. Stale quota readings are skipped
without changing state; last-seen buckets live per provider in
`~/.local/state/jarvis/claude-usage-notify.json`, alongside an optional
`discord: {"channel_id", "message_id"}` sticky record. Legacy Claude-only state is
migrated automatically.

## Privacy filter

`privacy-filter.py` reads text on stdin. Exit 0 prints sanitized text to stdout;
any non-zero exit or timeout means **do not post**. Every outbound Discord text
— bridge replies, `jarvis post`, and `kevin-dialogue` messages — passes through
it. The filter fails closed; `kevin-dialogue` blocks before posting any line and
exits 4.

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
- [ ] `systemctl --user list-timers jarvis-watchdog.timer` shows a run within
      2 minutes; `jarvis watchdog --dry-run --plain` prints `healthy` with a
      recent heartbeat and does not restart the unit.
- [ ] `jarvis stop` prints nothing extra, writes `watchdog-hold`, and the next
      watchdog run prints `skipped`; `jarvis start` clears the marker.
- [ ] `kill -TERM <bridge pid>` makes systemd restart the bridge within 10s:
      `systemctl --user show -p NRestarts jarvis-bridge.service` increments.
- [ ] `jarvis logs --plain` shows bridge lines; `jarvis logs -f` follows them;
      `jarvis sessions --plain` and `jarvis approvals --plain` match state JSON.
- [ ] `jarvis ping quota --plain` posts a test line and `jarvis test opencode`
      (then `claude` as needed) passes both scoped-profile turns with the probe
      file created and the probe `sudo` command denied.
- [ ] Mention chat in a `chat`-policy channel: ping `hi`, share a fact, ping
      `bye`, then ping `what did I tell you?`; replies address the speaker and
      recall the fact, memory files are 0600, and `git status` shows no memory
      or identity files.
- [ ] Group chat in a `group-chat`-policy channel: one member pings `hi`, a
      second member continues without a ping in the same session, each speaker
      is identified, only participant mentions survive, per-user memory files
      stay separate, any member saying `bye` ends it, and `git status` shows no
      group state or identity files.
- [ ] Rollback works: `jarvis stop && fm-firstmate-channels start`.

See also `plans/jarvis-discord-bridge.md` for the full design,
[Jarvis mention chat with private memory](jarvis-mention-chat.md),
[Jarvis group chat](jarvis-group-chat.md),
`prompts/firstmate-harness-agnostic-bridge-review.md` for the brief review, and
[Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md) for the live
model-by-model checklist with expected replies.
