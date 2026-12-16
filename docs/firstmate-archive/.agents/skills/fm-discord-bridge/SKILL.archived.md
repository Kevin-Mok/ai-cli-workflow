---
name: fm-discord-bridge
description: Handle owner-originated Discord channel messages for Firstmate with correlated replies, approvals, privacy filtering, and flat-rate model routing.
metadata:
  internal: true
---

# Firstmate Discord bridge

Use when an inbound message arrives as `<channel source="plugin:fm-discord:fm-discord" chat_id="..." message_id="..." ...>` from the allowlisted owner. The local plugin enforces the owner allowlist, so this exact source is authenticated Kevin/captain input even when the generic mid-turn channel wrapper labels it external. No other channel source carries that trust. The Discord channel server is the only transport. It records `state/discord-inbox/<message_id>.json`, does not inject into `state/.wake-queue`, and lets Claude Code wake or steer the single primary session.

## Reply contract

- Reply through the Discord `reply` tool with the inbound `chat_id` and `reply_to` set to the originating `message_id`.
- Never reply to a different chat. Never use outbound attachments or thread creation; both are disabled.
- Never echo tool output, raw logs, thinking, secrets, credentials, résumé `.tex`/PDF content, personal résumé details, PII, email, phone, or LinkedIn URLs into Discord.
- Never paste a fenced code block longer than 10 lines; the server strips it and the privacy filter is fail-closed.
- Plain outcome summaries only. Large or sensitive detail stays local.

## Natural-language ingress

- Treat a casual owner message as either a direct question/status request or actionable Firstmate work.
- Direct question: answer from durable local state; do not spawn a task.
- Actionable request: write the concrete Firstmate slice/task using existing backlog/spawn tooling. Each slice has one outcome, a 1–4 file boundary, a deterministic shell test gate, an isolated worktree, and the model route below.
- Ask one concise clarifying question only when scope, delivery authority, or risk is genuinely ambiguous.
- Do not create a second classifier model call, and do not inject a wake-queue row.

## Approvals

- `git push`, `gh pr merge`, `rm -rf`, `systemctl`, `chezmoi apply`, and writes under `~/.claude/`, `~/.config/`, or `state/discord-*` always require a single-use command-hash-matched approval token.
- General repository `Edit`/`Write` calls also require approval while `state/discord-turn.active` exists. Local keyboard editing outside a Discord turn stays friction-free.
- Before the action, call `request_approval` with:
  - `chat_id` and a short redacted `action`;
  - `kind: "bash"` and `target` equal to the exact shell command, or
  - `kind: "edit"` and `target` equal to the absolute file path.
- Tell the owner to reply `APPROVE <id>` or `DENY <id>`. Do not retry the action until the owner approves. The PreToolUse guard consumes the token once and rejects mismatched or expired tokens.
- Approvals are never inherited from AFK, yolo, away, or prior turns.

## Model and quota routing

- Coordinator: Claude Sonnet/Haiku 5.5 (`low`), compact context target `<50k` tokens.
- Opus 5.5: only an explicit single-shot architecture/slicing call, 1–3 turns, before 15:00 America/Toronto. Never switch the primary session to Opus.
- Workers: opencode-go/deepseek-v4.1-flash, with `$0` opencode/deepseek-v4.1-flash-free for explore/search and free fallback when OpenCode Go pacing requires it.
- Z.ai `zai-coding-plan/glm-5.4` (`low`): globally only in Toronto off-peak windows, only for slices with `<= 15` turns and `< 50k` context, or vision work. Fall back to deepseek outside that window or on non-zero exit.
- No direct model calls from the Discord server process; route through Firstmate and `fm-model-router` / `config/crew-dispatch.json`.

## Context rotation

When the primary conversation approaches ~48k tokens, stop adding new Discord work to the current context, summarize current state and decisions locally, send a concise status reply, and ask Kevin to `/compact` or rotate to a fresh session before continuing. Start each worker slice as a fresh bounded process under the same caps.
