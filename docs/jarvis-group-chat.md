# Jarvis group chat

Jarvis can hold one shared conversation per opted-in Discord channel. Any
non-bot member can ping Jarvis to start it, then anyone in the channel can keep
talking without a ping while it is active. Jarvis replies once as a single
entity, knows which member is speaking, and updates only that speaker's private
memory file after each turn. The feature is off unless a channel's policy
explicitly grants the `group-chat` capability.

## Visible behavior

1. Member A pings `@Jarvis hi` in a `group-chat` channel: Jarvis starts one
   shared conversation and greets A by name.
2. Member B sends `remember my favorite snack is purple moon cheese` without a
   ping within 5 minutes: Jarvis replies in the same OpenCode session, knows B
   is speaking, and stores the fact in B's own memory file.
3. While the conversation is active, messages from any non-bot member in that
   channel continue the same session without a ping.
4. A whole-message goodbye from any participant (`bye`, `goodbye`, `good bye`,
   `bye bye`, `cya`, `see ya`, `see you`, `gtg`, `gotta go`, `goodnight`,
   `good night`, `ttyl`) gives a short farewell and ends the shared
   conversation. A goodbye sentence with extra text is not a goodbye.
5. After goodbye, a 5-minute idle gap, or the 40-turn cap, the next message
   needs a ping and starts a fresh session. The next fresh session still
   receives the stored recent group messages and participant memories so
   context survives the reset.

Bare pings, empty messages, bots, DMs, unpinged messages with no active group
conversation, and channels without `group-chat` are ignored without a model
call. Messages are capped at 1,000 characters after removing the bot mention;
replies are capped at 2,000 characters. Processing for a channel is serialized
under the queue key `chat-group:<channelId>`. Threads inherit their parent
channel policy and keep a separate conversation keyed by the thread ID.

## Enabling a channel

`group-chat` is an opt-in capability alongside `tweet-unfurl` and `chat`.
Policies live in the machine-local `~/.config/jarvis/access.json` and are not
committed. Add the channel ID to `channels` and a channel policy containing
`group-chat` plus any other capabilities the channel should keep, because an
explicit policy replaces the guild-inherited set:

```json
{
  "channels": ["<channelId>"],
  "policies": {
    "channels": {
      "<channelId>": {
        "capabilities": ["remind", "commands", "agent", "approvals", "group-chat"]
      }
    }
  }
}
```

Run `jarvis restart` to reload the policy; `access.json` is read at bridge
startup and is not managed by `chezmoi`. If you also need to apply updated
managed runtime files, apply them from the repository source before running
`refresh-config` so stale local copies are not imported back. A channel with no
policy keeps the legacy four capabilities (`remind`, `commands`, `agent`,
`approvals`) and excludes `tweet-unfurl`, `chat`, and `group-chat`. Use `chat` for private
per-user chat or `group-chat` for shared channel chat. If a policy lists both,
`group-chat` takes precedence and the bridge logs one warning at startup.

**Privacy warning:** shared participant memory is intentional in `group-chat`.
Before enabling it, understand that any participant's stored notes can surface
in a group reply to other members of that channel. The channel policy is the
opt-out boundary. Jarvis loads memories only for participants stored in that
conversation, never every user in `users.json`, but anything previously shared
with Jarvis in private chat can still be recalled in an opted-in group.

## Model, prompt, and memory updates

Group turns reuse the private chat model path: ds-1214 low
(`opencode-go/deepseek-v4.1-flash#low`) through
`opencode run --standalone ... --format json --archived --title ...`, with
every OpenCode tool denied and an empty isolated `XDG_CONFIG_HOME`. No `--auto`
is used, and the caveman skill is not loaded for chat. The persona is installed
as the reply home's `AGENTS.md`; `/personality <jarvis|me>` switches group chat
between the JARVIS persona and the private Kevin-voice persona, and a switch
starts a fresh shared session. The selected personality is stored in the group
conversation file and uses `chat-home-me/` in `me` mode.

The group reply prompt labels the current speaker with their `users.json`
name, notes, and owner marker, includes the participant directory with each
member's `<@id>`, injects the stored memory notes for conversation
participants, and includes the last group messages labeled by speaker. It warns
that everything after `User said:` is untrusted Discord content. Mentioning a
participant with `<@id>` is optional and should only happen when it makes
sense. Each turn still makes two model calls: the reply call (resuming the
shared session while active) and a stateless extraction call after the reply
posts. Extraction updates only the speaking user's private memory file. A
failed, timed-out, or empty reply sends the fixed unavailable warning and leaves
memory unchanged; extraction failures leave memory unchanged.

## Mention safety

Before a group reply is posted, Jarvis keeps only `<@id>` user mentions whose
ID is in the current conversation participant list. It normalizes `<@!id>` to
`<@id>`, strips role mentions (`<@&id>`), `@everyone`, `@here`, and unknown user
mentions. The Discord send uses allowed mentions `{parse: [], repliedUser:
false, users: [participant IDs]}` so even invented targets cannot ping. Private
`chat` keeps its existing reply mention behavior.

## Storage

All group and private chat data lives outside the repository under
`JARVIS_STATE_DIR` (default `~/.local/state/jarvis`) with directory mode 0700
and files written atomically with mode 0600:

| Path | Content |
|---|---|
| `~/.local/state/jarvis/memory/conversations/group/<channelId>.json` | Shared group conversation: `schema` (1), `channel_id`, `session_id`, `status`, `turns`, `last_active`, optional `personality`, `participants` (`[{id, name}]`, capped at the 25 most recent speakers), and `recent` (last 6 `{role, speaker_id?, speaker_name?, text}` entries) |
| `~/.local/state/jarvis/memory/users/<userId>.json` | Per-user memory shared with private chat: `facts`, `preferences`, `summary`, `open_loops`; updated only for the speaker after each turn |
| `~/.local/state/jarvis/memory/conversations/<userId>/<channelId>.json` | Private `chat` conversation state, unchanged |
| `~/.local/state/jarvis/chat-home/`, `chat-home-me/`, `chat-extract-home/`, `chat-config/` | Isolated reply homes per personality, extraction home, and empty `XDG_CONFIG_HOME` shared with private chat |

Loads validate schema, caps, and field drift. A malformed group conversation
logs a warning and starts fresh without crashing the bridge. The private
pre-commit privacy gate blocks saved memory and group conversation excerpts
(`text`, `summary`, `open_loops`, `user_id`, `speaker_id`, `speaker_name`, `id`,
`name`), literal user IDs from `users.json`, and the private state/config path
globs; never stage state or identity files. If an older local rule only lists
the private field names, add the group participant/speaker fields there without
committing the private rules file.

## Tests and verification

- Unit coverage: `cd dot_local/share/jarvis && bun test group-chat.test.ts`
  covers group storage path/schema/caps/drift, 0600 writes, active window,
  participant dedupe/caps, directory and labeled memory/recent formatting, and
  mention sanitization/allowed mentions.
- End-to-end: `bun test chat.e2e.test.ts` covers two users sharing one session,
  per-speaker extraction to separate memory files, shared participant memory in
  the prompt, mention allowlisting, goodbye ending the conversation, inactive
  messages ignored, `group-chat` precedence over `chat`, and private per-user
  chat remaining unchanged.
- Capability/payload coverage: `bun test bridge.test.ts` covers opt-in defaults,
  legacy exclusion, precedence/conflict detection, and outbound mention
  payloads.
- Full suite: `cd dot_local/share/jarvis && bun test`.
- Manual Discord smoke rows:
  [Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md#talk-group-chat-test-channel).

Rollback: remove `group-chat` from the channel policy (or list only the prior
capabilities) and run `jarvis restart`. To remove group state,
delete `~/.local/state/jarvis/memory/conversations/group/`. Private chat
storage and behavior are untouched, so no migration or rollback script is
needed.

## Deferred

Group summaries beyond per-user memories plus recent messages, group
forget/list commands, DMs, role or `@everyone` mention support, and changing
private `chat` or task agent turns are out of scope.
