# Jarvis mention chat with private memory

Jarvis can hold a private, per-user conversation in an opted-in Discord
channel. A user pings the bot; Jarvis replies in that channel in the configured
persona, keeps durable notes about that user outside the repository, and recalls
them in later conversations. The feature is off unless a channel's
private policy explicitly grants the `chat` capability.

## Observable behavior

The MVP script, run as one user in one chat-enabled channel:

1. Ping `hi`: Jarvis greets the speaker by name in a new OpenCode session.
2. Send `remember my favorite snack is purple moon cheese` without a ping
   within 5 minutes: Jarvis replies in the same session and stores the durable
   fact privately.
3. Send `bye` without a ping: Jarvis gives a short farewell, marks the
   conversation ended, and stores the summary and open threads.
4. Ping `what did I tell you?`: Jarvis starts a new session, injects the
   stored memory, and recalls the snack.

Ping with text (`@Jarvis hi`) to start the conversation, and a whole-message
`bye` (`@Jarvis bye` or, while live, `bye`) to end it. While the conversation
is live, follow-up messages from that same user in that channel need no ping:
they are added to the conversation and answered. A bare ping has no text and
does nothing. Replies are Discord replies to the triggering message. Chat is
not available in DMs, is ignored from bot authors, and never runs in a channel
without `chat`.

## Enabling a channel

Chat is an opt-in capability alongside `tweet-unfurl`. Edit the machine-local
`~/.config/jarvis/access.json`; it is not committed to this repository. Add the
channel ID to `channels` and add a channel policy whose `capabilities` list
contains `chat` plus any other capabilities that channel should keep, because
an explicit policy replaces the guild-inherited set:

```json
{
  "channels": ["<channelId>"],
  "policies": {
    "channels": {
      "<channelId>": {
        "capabilities": ["remind", "commands", "agent", "approvals", "chat"]
      }
    }
  }
}
```

Run `refresh-config` (`rf`) and `jarvis restart`. A channel with no policy
keeps the legacy four capabilities (`remind`, `commands`, `agent`,
`approvals`) and excludes `tweet-unfurl`, `chat`, and `group-chat`. If a policy
lists both `chat` and `group-chat`, `group-chat` takes precedence and the
bridge logs a warning at startup. Restart the bridge after changing the policy;
the `me` persona file is read at bridge startup too.

## Conversation lifecycle

- One conversation per `(channel, user)`. Messages from the same user in
  different channels have separate conversations.
- A conversation is active until a 5-minute idle gap, 40 turns, or a whole
  message goodbye (`bye`, `goodbye`, `good bye`, `bye bye`, `cya`, `see ya`,
  `see you`, `gtg`, `gotta go`, `goodnight`, `good night`, `ttyl`). A goodbye
  sentence with extra text is not a goodbye. While active, unpinged messages
  from the same user in the same channel continue the conversation. After
  goodbye or idle expiry, the next message needs a ping.
- Each turn makes two headless model calls. The first generates the reply and
  continues the stored session while the conversation is active. The second is
  a stateless memory extraction after the reply posts; it is not affected by
  the conversation session and cannot change the reply.
- Messages are capped at 1,000 characters after removing the mention. Replies
  are capped at 2,000 characters. Message processing per `(channel, user)` is
  serialized through the bridge queue.
- Bare pings, empty messages, bots, DMs, unpinged messages with no active
  conversation, and channels without `chat` are ignored without a model call.
- Image attachments on the triggering message and on the Discord message it
  replies to are downloaded at turn time and passed to the reply subprocess
  with `--file <path>`. Discord image content types (`image/*`) and image
  filename extensions (for `application/octet-stream` or missing content type)
  are accepted; up to 4 images per turn and 10 MiB per image. The reply prompt
  lists each attached filename and whether it came from this message or the
  referenced message, framed as untrusted Discord content. The memory
  extraction call stays text-only and receives no files. Failed, empty, or
  oversized downloads are logged and skipped without failing the reply.
- A failed, timed-out, or empty reply sends the fixed warning
  `Jarvis is unavailable right now. Please try again shortly.` and leaves
  memory unchanged. A failed or malformed extraction logs an error and also
  leaves memory unchanged.

## Model, persona, and isolation

Chat turns use the 1214 low path (`opencode-go/deepseek-v4.1-flash#low`) with
`opencode run --standalone ... --format json --archived --title ...`; replies
resume with `-s <sessionId>`. Chat never uses `--auto`. The subprocess runs
with every OpenCode tool denied through `OPENCODE_CONFIG_CONTENT` and with
`XDG_CONFIG_HOME` pointed at an empty private `chat-config/` directory, so
global instructions do not load.

The reply subprocess runs in `chat-home/`, whose `AGENTS.md` is the selected
persona. All three personalities live in the private personalities checkout at
`~/coding/jarvis-personalities/personas/` (override with
`JARVIS_PERSONALITIES_DIR`); the bridge reads them directly, falling back to
`~/.config/jarvis/personality-<name>.md` if absent, with individual
`JARVIS_PERSONA_FILE` / `JARVIS_ME_PERSONA_FILE` / `JARVIS_LEO_PERSONA_FILE`
overrides. None are committed to the public repository.
`/personality <jarvis|me|leo> [version]` (alias `/p`) switches chat state; the
optional `version` option autocompletes manual persona version tags and omitting
it selects the current latest file. If a file is missing or empty,
`/personality me|leo` returns an unavailable error and leaves state unchanged;
an invalid or unavailable version also leaves state unchanged. Historical
content is read with `git show personas/<name>/<version>:personas/<name>.md`
from the private checkout without touching its working tree. `/version` (`/v`)
returns ephemeral latest manual personality version tags from the private
checkout (`personas/<name>/v<major>.<minor>.<patch>`, or `unavailable` when no
tag exists), listing all three when no name is given or one with `/version
<jarvis|me|leo>`. Commits never create or bump versions automatically. The selected personality and
optional version are persisted in `sessions.json`, chat/group conversations,
and `channels.json` via `/bind`, shown by `/status`, and reset to `jarvis`
latest by `/default`. Changing personality or version starts a fresh reply
session and uses `chat-home-me/`, `chat-home-leo/`, or
`chat-home-<personality>-<version>/` (dots sanitized to `_`) so persona
`AGENTS.md` files never overwrite each other; group chat honors the same
setting. The extraction subprocess runs in the empty `chat-extract-home/`.
The caveman skill is not loaded for chat; task channels keep their existing
persona and their `chat` capability is never granted.

## Private storage

All identity, preference, and conversation data lives outside the repository
under `JARVIS_STATE_DIR` (default `~/.local/state/jarvis`) and
`JARVIS_CONFIG_DIR` (default `~/.config/jarvis`):

| Path | Mode | Content |
|---|---|---|
| `~/.config/jarvis/users.json` | 0600 | `users.<id>.{name, notes}` and `reminder_ping_users`; managed by `jarvis users add/list` |
| `~/coding/jarvis-personalities/personas/` | 0600 files | Default private source for `jarvis`, `me`, and `leo` personas (`JARVIS_PERSONALITIES_DIR` overrides) |
| `~/.config/jarvis/personality-{jarvis,me,leo}.md` | symlink 0600 | Fallback persona files when the private checkout is unavailable |
| `~/coding/jarvis-personalities/assets/leo/{thinking,speaking}.gif` | 0600 files | Optional `leo` state GIFs; thinking placeholder is deleted after reply and speaking GIF attaches to the reply (`JARVIS_LEO_ASSET_DIR` overrides) |
| `~/.local/state/jarvis/memory/conversations/<userId>/<channelId>.json` | 0600 | One conversation: `session_id`, `status`, `turns`, `last_active`, `personality`, optional `personality_version`, and the last 6 `{role, text}` messages |
| `~/.local/state/jarvis/memory/users/<userId>.json` | 0600 | User memory: `facts` (`{text}` objects), `preferences` (`{text}` objects), `summary`, and `open_loops`; capped at 50 facts, 20 preferences, 5 open loops, 200 characters per entry, and 400 characters for summary |
| `~/.local/state/jarvis/chat-home/` | dir, `AGENTS.md` 0600 | Isolated reply home with the JARVIS persona |
| `~/.local/state/jarvis/chat-home-me/` | dir, `AGENTS.md` 0600 | Isolated reply home with the private `me` persona |
| `~/.local/state/jarvis/chat-home-<personality>-<version>/` | dir, `AGENTS.md` 0600 | Isolated reply home materialized from a historical persona version |
| `~/.local/state/jarvis/chat-extract-home/` | dir | Empty isolated extraction home |
| `~/.local/state/jarvis/chat-config/` | dir | Empty `XDG_CONFIG_HOME` for chat subprocesses |
| `~/.local/state/jarvis/chat-images-<random>/` | dir 0700, files 0600 | Transient downloaded chat images for one reply turn; removed after the reply call |

Writes are atomic temp-file renames with mode 0600; directories are created
0700. Loads validate the schema and caps. A malformed or drifted memory or
conversation file logs a warning and starts fresh rather than crashing the
bridge. Unknown users fall back to their Discord username and still get their
own memory file.

The private `users.json` file is the identity source for chat speaker names,
notes, owner marker, and reminder pings. `jarvis users add <userId> <name>
[--notes <text>] [--ping]` upserts it with mode 0600; `jarvis users list`
masks IDs to the first 4 and last 4 digits. `jarvis doctor` prints a
non-fatal `WARN` when `users.json` is missing or not 0600.

## Privacy gate

The private pre-commit/privacy-gate rules use `forbidden_literal_sources` so
saved user memory and identities cannot be committed:

- A `keys` source reads the user IDs from `users.json` `users` object keys.
- A `fields` source reads `text`, `summary`, `open_loops`, `user_id`,
  `speaker_id`, `speaker_name`, `id`, and `name` under `memory/` with a minimum
  length (20 characters in the live rule), so durable facts, participant labels,
  and conversation excerpts are blocked while short generic values do not flood
  findings.
- Private path globs cover `**/.config/jarvis/**` and
  `**/.local/state/jarvis/**`.

Sources fail closed (exit 2) when missing, non-0600, unreadable, malformed,
inside the repository, or invalid, and never echo the path or contents. The
`private_user_info` category is reported by name, is not approvable, and
sanitizes to `<private-user-info>`. Live setup details are in
[the privacy-gate smoke checklist](smoke-tests.md#local-pre-commit-privacy-gate).
Never stage private identity, memory, or conversation files.

Group conversations are a separate opt-in `group-chat` capability; see
[Jarvis group chat](jarvis-group-chat.md).

## Tests and verification

- Offline end-to-end: `cd dot_local/share/jarvis && bun test chat.e2e.test.ts`
  uses a fake Discord transport and fake `opencode` to prove the four-step
  script, session reuse/reset, 0600 storage, prompt injection of stored facts,
  referenced-image download and `--file` handoff, tool denial, config
  isolation, and policy/bot/DM/ping/empty/length gating.
- Unit coverage: `chat.test.ts`, `users.test.ts`, and `bridge.test.ts` cover
  parsers, caps, drift recovery, identity masking, capability resolution, and
  the bridge hook.
- Live model check: `JARVIS_LIVE=1 bun test chat.live` runs the four-step
  script against real ds-1214 through OpenCode with a temporary state
  directory and synthetic identity; it tolerates one extraction retry for the
  snack fact.
- Full suite: `cd dot_local/share/jarvis && bun test`.
- Manual Discord smoke rows: [Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md#talk-mention-chat-test-channel).

Rollback: remove `chat` from the channel policy (or set it to an empty list)
and run `jarvis restart`. To remove saved data, delete the private
`memory/users/` and `memory/conversations/` files; they are outside Git.
Removing the `forbidden_literal_sources` key from the private rules and
re-running `privacy-gate install` turns the gate rule off.

## Deferred

DMs, memory forget/list commands, and chat enable/disable CLI commands are out
of scope for this version. For one shared conversation per opted-in channel
using the same private chat model path and per-user memory files, see
[Jarvis group chat](jarvis-group-chat.md).
