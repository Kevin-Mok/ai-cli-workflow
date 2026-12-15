# Handoff to Gemini: orchestrator test order, switching, Discord messenger

Written 2026-12-15 18:15 EST. Every claim was true then but may have moved on.
Check branches, processes and quotas before acting on them.

## Your task

1. Suggest which orchestrator to test, in what order, as the best one the user
   can afford on current usage. Orchestrators stay interchangeable.
2. Design how to switch the orchestrator, including for the Discord session.
3. Evaluate this idea: the Discord messenger is DeepSeek V4.1 Flash (1214)
   Free, so messaging costs nothing. It turns a chat message into a short,
   well-articulated spec and sends it to the orchestrator.

Reply with a ranked order, one switching design, a yes or no on the messenger
with reasons, and the smallest implementation. Prefer little new glue code.

## State

- Branch `feat/native-subagent-orch` (worktree `.worktrees/native-orch`),
  commit `d6f6733`, pushed, no PR, not merged.
- How it works and how to revert:
  `docs/workflows/native-subagent-orchestration.md`. Master rules:
  `dot_claude/native-orch.md`. Launcher:
  `dot_local/bin/executable_fm-firstmate-channels`.
- Activated on the machine with a targeted `chezmoi apply`. Jarvis relaunched
  with `FM_NATIVE_ORCH=1` and answered on Discord with the new rules.
- No real `opencode run` delegation has been tested end to end.
- A full `chezmoi apply` from the worktree is unsafe: the main checkout has
  uncommitted files newer than the branch. Apply named targets only.

## Diagnostics (18:12 EST, `ai-pace --plain --details`, `zai-quota`)

| Lane | Model | Left | Pace | ai-pace status |
|---|---|---|---|---|
| Claude Pro | Sonnet 5.5 | 5h 85%, 7d 66% (resets in ~2d) | slow | Use now (expiring) |
| OpenCode Go | DeepSeek V4.1 Flash | 5h 100%, 7d 55%, 30d 59% (27d left) | 4.0x fast | Throttle |
| Codex Free | gpt-6-luna | 30d 80% | 1.8x fast | Throttle |
| Z.ai Lite | GLM-5.4 | 5h 100%, 7d 59% | 1.4x fast | Throttle |

- ai-pace advises saving Opus for the 20:30 run.
- Claude extra-usage credit is partly spent, so the stack is not strictly $0
  beyond subscriptions. Confirm that setting with the user.
- Jarvis was running **Haiku 5.5**, not Sonnet 5.5. The launcher passes no
  `--model`, so it inherits whatever `/model` last saved as the default.
- Jarvis context was 77k tokens shortly after launch. Each Discord turn
  replays it against Claude quota.
- Jarvis's reply still listed Firstmate crew-dispatch rules next to the
  native-orch rules. The appended prompt does not remove
  `~/coding/firstmate/AGENTS.md`, so which rules win on a real code task is
  unproven.
- `fm-firstmate-channels status` says the Discord server process is not
  detected. This is a false negative: `bun server.ts` was running under the
  `plugins/fm-discord` directory. The check's pattern needs fixing.
- `fm-discord-healthcheck.timer` is active.

## Starting suggestion (challenge it)

1. Sonnet 5.5: default orchestrator. Its quota is expiring.
2. DeepSeek 1214 Free as orchestrator: zero-cost baseline to compare against.
3. Opus 5.5: only for hard planning, when Claude headroom allows.
4. GLM-5.4 (`low`): off-peak, small slices.
5. gpt-6-luna: backup.
6. MiniMax M4, Kimi K3.1 Pro on Go: last, Go is 4.0x over monthly pace.

Run one identical small repo task per orchestrator. Record pass or fail, turns,
quota spent and wall time.

Switching sketch: an `FM_ORCH_MODEL` variable in the launcher that adds
`--model`. That covers Claude models only. In OpenCode use `--model` or
`/models`.

## Constraints on the messenger idea

- `fm-discord` is a Claude Code channel plugin (MCP server). Whether OpenCode
  can consume it is unverified. If not, a free messenger needs a separate
  bridge, and two processes must not consume the same bot token.
- Free-tier models may retain prompts. A free messenger sees every Discord
  message.
- Approvals use a single-use `APPROVE <id>` flow with an owner allowlist. A
  messenger must pass that through verbatim and never paraphrase or grant it.
- The older `firstmate-discord-bridge.service` must stay disabled.
- The user wants few dependencies and an easy revert.

## Suggested skills (for a Claude Code successor)

`cto-jarvis`, `claude-api` (model and limit facts), `mattpocock-skills:tdd`
(launcher changes), `commit-session`.
