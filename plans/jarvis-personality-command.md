# Jarvis personality command and Kevin voice persona

## Purpose and observable outcome

Add a `/personality` slash command (and `!personality`/`/p`/`!p` fallback)
that switches Jarvis mention chat between the default `jarvis` persona and a
private `me` persona that talks like Kevin. The `me` style document lives
outside this repository at `~/.config/jarvis/personality-me.md` and is never
tracked. A personality switch starts a fresh mention-chat session so the new
persona takes effect immediately.

## Current context

- Mention chat loads one persona file at bridge startup (`JARVIS_PERSONA_FILE`
  or `dot_local/share/jarvis/jarvis-persona.md`) and writes it to a shared
  `chat-home/AGENTS.md` through `ensureChatHome` in `chat.ts`.
- Slash command definitions live in `dot_local/share/jarvis/commands.json`;
  state is resolved by `resolveChat` and mutated by `applyCommand` in
  `bridge.ts`, persisted in `sessions.json` and `channels.json` via `/bind`.
- Conversation files (`chat.ts`, `group-chat.ts`) persist session ids; loading
  a session with a different persona would keep the old system prompt, so
  conversations must record the effective personality.
- The private Discord archive at
  `/mnt/usb-8tb/discord-archive/data/index/archive.sqlite` is the source for
  style analysis, not for raw message dumps in tracked files.

## Assumptions and decisions

- Personality is part of the existing chat state model (`ChatState`), defaulting
  to `jarvis`; `/default` resets it to `jarvis`; `/bind` saves it on channels;
  `/status` shows it.
- `me` persona path is `JARVIS_ME_PERSONA_FILE` or
  `~/.config/jarvis/personality-me.md`, keeping it private and outside repo.
- If the `me` persona file is missing or empty, `/personality me` replies with
  an unavailable error and does not switch.
- `me` mention-chat home is `chat-home-me/` to avoid concurrent `AGENTS.md`
  overwrites with `jarvis` (`chat-home/`); extraction home stays shared.
- Both private mention chat and group chat honor the selected personality.
- Existing `persona` option remains for compatibility/tests; new optional
  `mePersona` and `personalityFor` options drive selection.
- `replyPrompt`/`groupReplyPrompt` omit the "addressed as sir" instruction in
  `me` mode so the Kevin voice is not contradicted.

## Implementation checklist

- [x] Add RED tests for `resolveChat`/`applyCommand` personality default,
  switching, validation, `/default`, `/status`, `/bind` persistence, and me
  persona availability; add chat tests for persona-file selection, fresh
  session on personality change, per-personality chat home, and group chat.
- [x] Update `bridge.ts`: `ChatState.personality`, `resolveChat`, `applyCommand`,
  startup persona loading (`JARVIS_ME_PERSONA_FILE`), state/bind persistence,
  createChat wiring.
- [x] Update `chat.ts`: personality selection helper, per-personality home,
  private and group conversation personality tracking/reset, prompt owner text.
- [x] Update `group-chat.ts`: optional conversation personality schema and
  prompt personality handling.
- [x] Add `/personality` (`p`) to `commands.json`.
- [x] Generate private `~/.config/jarvis/personality-me.md` (0600) from archive
  style statistics and hand-written behavioral/style guidance with no raw
  private message dump.
- [x] Update `docs/jarvis.md`, `docs/jarvis-mention-chat.md`, and
  `dot_local/share/jarvis/contract.md`.
- [ ] Apply live via `refresh-config`/`rf` (or scoped chezmoi apply), restart
  bridge, verify command sync, run focused and full Jarvis tests.

## Risks, edge cases, rollback points

- Protected dirty state before work: `M dot_config/opencode/opencode.json`,
  untracked `os`, `subprocess`, `sys`; never stage or alter these.
- Existing conversation files lack `personality`; treat missing as `jarvis` so
  legacy sessions continue.
- Group conversation parser must reject invalid personality values while still
  accepting legacy files.
- Changing persona while a chat is active drops the old session id (fresh
  session) rather than reusing a session with the wrong system prompt.
- Rollback: revert the focused commit, delete private persona file, restart
  bridge. No data migration is destructive.

## Verification

- `cd /home/kevin/linux-config/dot_local/share/jarvis && bun test`
- targeted `bun test bridge.test.ts chat.test.ts group-chat.test.ts`
- `jarvis restart` then `jarvis status`/logs for command sync and startup
- inspect `~/.config/jarvis/personality-me.md` mode and absence from git status
- `git diff --stat` and staged diff before commit; fetch-rebase-push.

## Progress and review notes

- [x] Focused and full Jarvis tests passing (updated command-count fixture).
- [x] Apply live via scoped chezmoi, restart bridge, verify command sync (`synced 26 commands to guild ...`, no missing `me` persona warning).
- [x] Commit and push (milestone subject: `feat(jarvis): add personality command`).
- [x] Follow-up live report: `/personality` missing in the hevin `#jarvis`
  channel because its guild policy only synced `remind`/`r`; include
  `policies.channels` overrides for channels in that guild during startup
  command sync. Verified after apply/restart: hevin guild command list synced 22
  commands including `personality` and `p`, full tests pass (229 pass, 1 skip,
  0 fail), commit and push follow-up.
