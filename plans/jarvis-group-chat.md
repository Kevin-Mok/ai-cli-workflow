# Jarvis group chat

## Purpose And Observable Outcome

Add an opt-in shared group conversation to Jarvis in Discord. A user pings
Jarvis in a channel whose policy grants `group-chat`; that starts one shared
conversation for the channel. While the conversation is active (5-minute idle
gap, 40-turn cap), any non-bot member's message in that channel continues the
same OpenCode session without a ping, and Jarvis replies once as a single
entity in the channel flow. Each message tells Jarvis which member is speaking.
Jarvis may tag another participant with a Discord user mention when it makes
sense, but never has to, and never pings `@everyone`, `@here`, roles, or
non-participants. A whole-message goodbye from any member ends the shared
conversation.

Private per-user memory files stay per user. Group replies intentionally load
the remembered context of conversation participants and share it inside the
group prompt, as requested. Memory extraction after each group turn updates
only the speaking user's memory file. Existing private `chat` behavior is
unchanged.

## Current Context And Relevant Files

- `dot_local/share/jarvis/chat.ts` (795 lines) implements private mention chat:
  per-`(channel, user)` conversations under
  `memory/conversations/<userId>/<channelId>.json`, per-user memory under
  `memory/users/<userId>.json`, two model calls per turn (reply plus extraction),
  image `--file` handoff, queue serialization, and prompt construction.
- `dot_local/share/jarvis/bridge.ts` declares `ALL_CAPABILITIES` and
  `OPT_IN_CAPABILITIES`, dispatches `chat?.handle` in `messageCreate`, and
  provides `sendOutbound` with `allowedMentions: { repliedUser: false }` for
  replies.
- `docs/jarvis-mention-chat.md` documents behavior, storage, privacy, tests, and
  lists "Group conversations" under Deferred.
- `docs/jarvis.md` documents capability policy, CLI, state/config paths, and
  smoke-test links. `docs/jarvis-smoke-tests.md` holds manual Discord checks.
- Tests: `chat.test.ts`, `chat.e2e.test.ts`, `bridge.test.ts`, `users.test.ts`,
  `reminders.test.ts`, `probe.test.ts`, `setup-server.test.ts`.
- Pre-existing untracked files `os`, `subprocess`, `sys` at repository root are
  unrelated and stay untouched.

## Decisions And Assumptions

- Add a new opt-in capability `group-chat`. Do not change private `chat`
  semantics. A channel policy chooses `chat` for private per-user chat or
  `group-chat` for shared group chat; if a policy lists both, `group-chat` takes
  precedence and the bridge logs a warning once at startup. Legacy channels with
  no explicit policy keep the default capabilities and exclude both `chat` and
  `group-chat`.
- One active group conversation exists per Discord channel ID. Threads inherit
  the parent policy and keep a separate conversation keyed by thread ID, matching
  private chat behavior. DMs, bot authors, bare pings, and channels without
  `group-chat` are ignored without a model call.
- Group trigger and continuation match private chat: ping with text starts a
  conversation; while active, unpinged messages from any member continue it;
  after goodbye or idle expiry a new ping is needed. A whole-message goodbye
  from any participant ends the shared conversation. Input is capped at 1,000
  characters after removing the bot mention; replies are capped at 2,000
  characters. Per-channel serialization uses queue key `chat-group:<channelId>`.
- Group state lives at
  `memory/conversations/group/<channelId>.json` with schema
  `{schema, channel_id, session_id, status, turns, last_active, participants:
  [{id, name}], recent: [{role, speaker_id?, speaker_name?, text}]}`. It is
  written 0600 atomically and validates caps and drift on load, starting fresh on
  malformed data like private conversations. `participants` is capped at 25
  (most recent speakers) and `recent` at 6 entries. A group session resumes
  while active; a fresh group session injects recent speaker-labeled messages
  plus participant memories so context survives idle expiry.
- The group reply prompt includes the participant directory (name and Discord
  `<@id>`), the current speaker with their `users.json` notes/owner marker, and
  labeled memory notes for each stored participant. It instructs Jarvis to label
  untrusted Discord content exactly as private chat does, to address the current
  speaker, and that mentioning a participant with `<@id>` is optional. Memory
  extraction runs for the current speaker only and updates that speaker's
  `memory/users/<userId>.json`, preserving per-user storage.
- Mention safety: after a group reply is generated, keep only `<@id>` user
  mentions whose ID is in the current conversation participant list; strip role
  mentions, `@everyone`/`@here`, and unknown user mentions. Send the reply with
  `allowed_mentions` set to `parse: []`, `repliedUser: false`, and only the
  participant user IDs allowed. Private chat keeps its existing reply mention
  behavior.
- Shared memory in a group is intentional: any participant's stored notes can
  surface in a group reply. The channel policy is the opt-out boundary, and docs
  warn about this before enabling `group-chat`. Memory files remain outside Git
  and under the existing privacy-gate private paths; confirm privacy-gate field
  extraction also covers participant/speaker IDs or add them to the private rule
  configuration without echoing values.
- Keep modules cohesive: put group-specific types, path, parse/load/save,
  participant directory, memory formatting, recent-line formatting, and mention
  sanitization in a new `dot_local/share/jarvis/group-chat.ts`; keep orchestration
  in `createChat` and avoid growing `chat.ts` beyond roughly 1,000 lines.
- No new slash commands or CLI subcommands. Setup is machine-local
  `~/.config/jarvis/access.json` policy plus `jarvis restart`.
- Non-goals: DMs, per-channel group summaries beyond per-user memories plus
  recent messages, group memory forget/list commands, changing private chat,
  changing task agent turns, or adding role/`@everyone` mention support.

## Implementation Checklist

- [x] Capture pre-existing dirty state (`git status --short`) and confirm the
      local `~/.config/jarvis/access.json` policy shape and privacy-gate coverage
      for group memory fields.
- [x] Write failing tests first (RED):
  - `group-chat.test.ts` for group path/schema/caps/drift, active window,
    participant directory, labeled participant memories, recent formatting, and
    mention allowlist sanitization/stripping.
  - `chat.e2e.test.ts` group scenario using two synthetic users and the fake
    transport/model: ping starts, second user continues unpinged in the same
    session, prompt contains both users' memories and speaker labels, memories
    save to separate per-user files, only participant mentions survive and are
    sent via `allowedMentions`, goodbye from any member ends, unpinged inactive
    messages and channels without `group-chat` are ignored, and private `chat`
    conversations stay per-user.
  - `bridge.test.ts` for `group-chat` being opt-in, legacy default exclusion,
    precedence when both `chat` and `group-chat` are set, and reply mention
    options passed through `sendOutbound`.
- [x] Implement `group-chat.ts` helpers and `createChat` group handler:
  `handleGroup` (or equivalent), shared model/image turn path, group queue and
  pending keys, reply post-processing, and per-speaker extraction updates.
- [x] Extend `replyPrompt`/group prompt path so private prompts stay unchanged
  and group prompts carry participant directory, shared memories, optional
  mention guidance, and setting-appropriate farewell text.
- [x] Update `bridge.ts` capabilities, `messageCreate` dispatch, and
  `sendOutbound` allowed-mentions plumbing; keep private chat reply payloads
  unchanged.
- [x] Verify privacy gate handling for new group fields and update private rule
  fields/paths if needed; do not stage `~/.config/jarvis` or
  `~/.local/state/jarvis`.
- [x] Update documentation: new `docs/jarvis-group-chat.md` starting with a plain
  overview, `docs/jarvis.md` capability/state/policy references,
  `docs/jarvis-mention-chat.md` deferred list and cross-link, and
  `docs/jarvis-smoke-tests.md` grouped manual Action/Expected rows.
- [x] Run focused tests, full `bun test`, type check if configured, live probes
  `jarvis test claude` and `jarvis test opencode` with Claude `haiku` medium and
  OpenCode `ds-1214` (`opencode-go/deepseek-v4.1-flash#low`); manual Discord
  smoke through a test channel policy remains pending because no local channel
  policy enables `group-chat` yet.
- [ ] Record exact commands, outputs, exit status, plan updates, and unresolved
  risks here; update related plan status and commit matching plan/docs/code only
  after implementation is requested and verified.

## Risks, Edge Cases, Rollback, Protected State

- Shared participant memories can leak private facts into a group reply. This
  is accepted for opted-in `group-chat` channels; docs must call it out and code
  must only load memories for participants stored in that conversation, never
  every user in `users.json`.
- Model output could invent or mention unauthorized users. Post-process replies
  to strip unknown/role/global mentions and restrict Discord `allowedMentions`.
- Concurrent messages from multiple members must not race the shared session.
  Serialize by channel key and count pending turns per channel.
- A member joining mid-conversation adds themselves to participants when their
  turn runs; cap participant storage so long-lived channels do not grow
  unbounded.
- Capability enumeration is used for command sync's `adminOnly` check. Verify
  existing guild policies still sync the same commands after adding
  `group-chat`, or adjust the check without weakening authorization.
- Rollback: remove `group-chat` from the channel policy (or list only prior
  capabilities), run `jarvis restart`; delete
  `memory/conversations/group/` to remove group state. Private chat storage and
  behavior are untouched, so no data migration or rollback script is needed.
- Protected dirty state: untracked root files `os`, `subprocess`, `sys` are not
  this task's work and must not be deleted, staged, or bundled.

## Verification

- RED: new group tests fail for missing capability/behavior before
  implementation.
- GREEN focused: `cd dot_local/share/jarvis && bun test group-chat.test.ts chat.e2e.test.ts bridge.test.ts`
  exits 0 with group, private-chat, and capability coverage passing.
- Full regression: `cd dot_local/share/jarvis && bun test` exits 0.
- Live probes: `jarvis test claude` and `jarvis test opencode` exit 0 after
  bridge changes.
- Manual Discord smoke: in an opted-in test channel, user A pings to start,
  user B replies unpinged in the same flow; Jarvis knows each speaker, uses a
  participant mention only when natural, loads shared participant notes, writes
  separate per-user memory files, and ends after any member says `bye`. Confirm
  a legacy or private `chat` channel behaves exactly as before.
- Docs check: policy example, state paths, privacy warning, deferred list, and
  smoke rows match final behavior.

## Progress, Evidence, And Review Notes

- Status: implementation, automated verification, docs, live adapter probes,
  and live deployment complete. Manual Discord smoke through the freshly
  opted-in test channel remains pending until human participants send messages.
- Evidence:
  - Pre-existing dirty state captured: untracked root `os`, `subprocess`, `sys`
    left untouched. Local `access.json` inspected read-only; private privacy
    rule updated outside the repo to add `speaker_id`, `speaker_name`, `id`, and
    `name` under the existing `memory` field source (mode 0600 preserved).
  - RED tests were authored first: `group-chat.test.ts`, group/precedence/private
    cases in `chat.e2e.test.ts`, and capability/payload cases in
    `bridge.test.ts`; initial runs failed for missing `group-chat.ts` and
    missing behavior before implementation.
  - Focused GREEN: `cd dot_local/share/jarvis && bun test group-chat.test.ts chat.e2e.test.ts bridge.test.ts`
    exited 0 with 95 pass, 0 fail.
  - Full regression: `cd dot_local/share/jarvis && bun test` exited 0 with
    212 pass, 1 skip, 0 fail across 11 files (213 tests, 1019 expect calls),
    including the `bridge.e2e.test.ts` fake-session counter lockfile fix.
  - Live probes: `jarvis test claude --plain` exited 0 (PASS, 2 turns, resumed,
    edit allowed, sudo denied); `jarvis test opencode --plain` exited 0 (PASS,
    2 turns, resumed, edit allowed, sudo denied). Config uses Claude `haiku`
    medium and OpenCode `opencode-go/deepseek-v4.1-flash` low.
  - Privacy gate pytest: `python3 -m pytest tests/test_pre_commit_privacy_gate.py -q`
    gave 71 pass, 2 pre-existing failures (`reviewed fixture content changed` in
    manifest/history fixture checks unrelated to this change; index blobs were
    untouched by this unstaged work). Group paths remain covered by private
    path globs and local field extraction.
  - Manual Discord smoke rows added as 72–82 in `docs/jarvis-smoke-tests.md`.
  - Live deployment (2026-12-18): live `~/.local/share/jarvis` was missing
    `group-chat.ts` and held older `chat.ts`/`bridge.ts`, while the tested
    channel policy granted `chat` only. Backed up `~/.config/jarvis/access.json`
    (0600), changed that channel policy from `chat` to `group-chat` while
    preserving `remind`, and applied the three repo runtime files with targeted
    `chezmoi apply` to avoid `refresh-config` re-importing stale local copies.
    `jarvis restart` exited 0; `jarvis status --plain` reported active; logs
    showed `jarvis bridge online` without the chat/group-chat conflict warning;
    `jarvis doctor --plain` passed all 20 checks. Group conversation directory
    remains absent until first live group turn; manual Discord smoke is still
    pending human messages in the enabled test channel.
- Review notes: design decisions captured from user answers: per-user stored
  memories/chats remain per-user with a shared in-flow group reply, user
  memories are shared in group context, participants may tag each other only
  when natural, and any member can continue during the active window or end the
  conversation with goodbye. Implementation preserves active-conversation reset
  context by retaining prior `participants` and `recent`, keeps `chat.ts` at 985
  lines, and leaves private reply payloads unchanged while allowing group
  mention allowlists through `sendOpts`. Guild command sync preserves prior
  `adminOnly` authorization by excluding the new opt-in `group-chat` capability
  from that all-capabilities check.
