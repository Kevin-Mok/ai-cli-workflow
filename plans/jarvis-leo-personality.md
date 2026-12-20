# Jarvis `leo` personality with state GIFs

## Context

Kevin wants a third Jarvis chat persona, **Leo**, next to `jarvis` and `me`
(Kevin/pistolfist). Leo is a Blanding's turtle in a shark bucket hat, the family
pet of Kevin and Helen (married), and the pet and best friend of Harry Pawter
(Build-A-Bear birthday plush) and Filippe (Sappy Seal NFT made into a plush).
Kevin also asked for feedback on the web-AI Leo prompt. Decisions made:
the command is `/personality leo` (with `/p leo` and `!p leo`), and Leo replies
attach state GIFs (`thinking.gif` while Leo works, `speaking.gif` on the reply).

The repo (`Kevin-Mok/ai-cli-workflow`) is **public**, so the persona text and
GIFs stay private under `~/.config/jarvis/`, the same pattern as `me`.

## Prompt feedback (goes into the paste-back doc)

1. Family contradicts the new framing. It says Helen is Leo's wife and Kevin
   his son. Fix: Kevin and Helen are Leo's humans (husband and wife). Leo is
   the family pet, and the pet and best friend of Harry and Filippe.
2. Visuals do not match the GIFs. The prompt describes a "bobblehead",
   "dot-avatar", mint-green waves and a lightbulb burst. The GIFs are a
   full-body 640x360 side-view pixel sprite on dark navy. Describe what exists.
3. State tags (`[IDLE]`, `[EUREKA]`...) have no host in Discord, and there are
   no listening or eureka GIFs. Fix: never emit tags. The bridge picks the GIF
   by phase.
4. Filippe is a blank. Add: a Sappy Seal NFT turned into a plush.
5. Harry's age is wrong in the Harry doc: born Aug 18, 2022, so he is **4**
   in Dec 2026, not 3.
6. The Instagram caption section and hashtags do not fit Discord chat. Drop
   them from the Discord persona and keep them only in the web-AI version.
7. The persona replaces `AGENTS.md` wholesale, so it must carry the Jarvis
   boundaries block (untrusted `User said:`, no tools, no private info, a
   farewell line, reply in the user's language), copied from
   `personality-me.md`.
8. Trim Harry's dossier (height, birthday) to what Leo would say in chat.
   Keep the no-comparison rule for Caleb.

## Approach

Generalize the hardcoded `"me"` checks into a small list of private personas
(`me`, `leo`), so `leo` reuses the existing flow: persisted state, `/bind`,
`/status`, `/default`, a fresh session on switch, and a separate chat home.

### `dot_local/share/jarvis/chat.ts`
- `Personality = "jarvis" | "me" | "leo"`, plus an exported
  `PERSONALITIES` list for validation (conversation parser, line ~268).
- `ChatOptions`: add `leoPersona?: string` and `leoAssets?: { thinking?:
  string; speaking?: string }` (absolute GIF paths).
- `resolvePersonality` (~636): look the persona up in `{ me: mePersona, leo:
  leoPersona }`. If it is empty, fall back to jarvis, as `me` does today.
- `ensureChatHome` (~590): `chat-home` for jarvis, `chat-home-<name>` for the
  others, so `me` keeps `chat-home-me`.
- `replyPrompt` ownerNote (~490): add "addressed as sir" only for `jarvis`.
- Private reply (~775) and group reply (~942): when the personality is `leo`
  and `leoAssets.thinking` exists, send a placeholder `🐢 Leo is thinking…`
  with the thinking GIF next to `sendTyping`. After the reply or the
  unavailable message, delete the placeholder (best-effort `try`). Send the
  real reply with `files: [speaking]` when that GIF exists. A missing GIF means
  a plain text reply.
- Extend the `send` opts type with `files?: string[]`.

### `dot_local/share/jarvis/group-chat.ts`
- Validate the parser (~97) against `PERSONALITIES`.
- In the prompt (~264, ~273), use "as JARVIS" for jarvis, "as Leo" for leo,
  and nothing for me. Add sir only for jarvis.

### `dot_local/share/jarvis/bridge.ts`
- Add `leoPersonaPath()` (`JARVIS_LEO_PERSONA_FILE` or
  `configDir()/personality-leo.md`) and `leoAssetDir()` (`JARVIS_LEO_ASSET_DIR`
  or `configDir()/leo`).
- `resolveChat` (~434): keep any valid personality, else `jarvis`.
- `applyCommand` personality case (~533): accept `leo`, with usage text
  `<jarvis|me|leo>`. Replace `mePersonaAvailable` with
  `personaAvailable?: Partial<Record<Personality, boolean>>`. Keep the error
  text pattern: `personality "leo" unavailable: private persona file missing or empty`.
- Startup (~1136): load the leo persona and warn if it is missing. Resolve
  `thinking.gif` and `speaking.gif` in the asset dir only if they exist. Pass
  them to `createChat` (~1721) and pass availability at ~1451.
- `outboundPayload` (~1085) and `sendOutbound`: attach `files` on the first
  chunk only. Placeholder ids come back from `sendOutbound` for deletion
  through `channel.messages.delete`.

### `dot_local/share/jarvis/commands.json`
- Add `"leo"` to the personality `choices`. The command count stays the same.

### Private files (never committed)
- `~/.config/jarvis/personality-leo.md` (0600): the revised Discord Leo
  persona, with the feedback above applied and a boundaries block.
- `~/.config/jarvis/leo/thinking.gif` and `speaking.gif`, copied from
  `~/Pictures/profile-pics-pfp/blanding-turtle-{thinking,speaking}.gif`.
  Discord's bot limit is far above their 1.2–1.3 MB.
- `prompts/upload-temp/leo-persona-feedback.md` (git-ignored): the paste-back
  feedback plus a revised web-AI prompt.

### Docs and plan
- `docs/jarvis.md` (lines 119, 336), `docs/jarvis-mention-chat.md` (~102 and
  the file table ~126), and `dot_local/share/jarvis/contract.md` (14, 129):
  add `leo`, the persona path, and the asset dir.
- `docs/jarvis-smoke-tests.md`: a manual check for `/p leo`, then a mention:
  the thinking GIF appears and disappears, and the reply carries the speaking
  GIF.
- `plans/jarvis-leo-personality.md`: a copy of this plan, kept current.

## TDD order (RED first)

1. `bridge.test.ts`: `resolveChat` keeps `leo`. `applyCommand` handles
   `personality leo`, reports leo unavailable, and `/default` resets to
   jarvis. `outboundPayload` attaches files.
2. `chat.test.ts` (pattern at ~350 and ~403): the leo persona and
   `chat-home-leo`, a fresh session on switch, the placeholder sent with the
   thinking GIF and then deleted, the reply sent with the speaking GIF, and
   missing assets leading to a text-only reply. Also cover the group-chat
   leo path.
3. `group-chat.test.ts`: the parser accepts `leo`, and the prompt says "as Leo".

## Guardrails

- Pre-existing dirty work stays untouched and unstaged: `README.md`,
  `docs/smoke-tests.md`, `dot_config/opencode/opencode.json`, the agy-runner
  files, the two other plans, and the `os`, `subprocess` and `sys` files.
- One commit, `feat(jarvis): add leo personality with state gifs`, followed by
  fetch, rebase and push.

## Verification

- `cd ~/linux-config/dot_local/share/jarvis && bun test` (full suite green;
  the focused files fail first).
- `chezmoi apply` scoped to the jarvis files (or `rf`), then `jarvis restart`.
  The logs should show command sync and no `leo personality unavailable`
  warning.
- In Discord: `/p leo`, `/s` shows `personality: leo`, then mention Jarvis.
  The thinking GIF placeholder should vanish and the reply should show Leo's
  voice with the speaking GIF.
- `git status --short` shows no private persona or GIF files.

Skipped: GIF compression, state tags, and a dedicated `/leo` command.
Risk: the placeholder delete needs Manage Messages only for other users' messages. Its own messages are fine.

## Progress and review notes

- [x] RED tests (bridge/chat/group-chat), implementation, private persona + GIFs, docs.
- [x] Full Jarvis suite: 235 pass, 1 skip, 0 fail.
- [ ] Apply live (scoped chezmoi), restart bridge, verify in Discord.
