# Private Discord channel for Firstmate

Connect one allowlisted owner's Discord DMs to the single Claude Code Firstmate primary without running an LLM while idle. The local vendored plugin listens on the Discord Gateway, delivers owner messages into the existing Claude session as source `plugin:fm-discord:fm-discord` (authenticated owner input, including mid-turn channel notifications), correlates replies to the originating message ID, gates destructive actions behind owner approvals, and applies a fail-closed privacy filter to every outbound message.

The legacy Codex `firstmate-discord-bridge.service` remains disabled. Do not enable it alongside this channel; two Discord Gateway clients using the same bot token would duplicate delivery.

## Components

- Plugin source: `plugins/fm-discord/` (vendored from official Claude Code Discord plugin 0.0.6, Apache-2.0; local patches add idempotency, approvals, and privacy).
- Privacy filter: `bin/fm-discord-privacy-filter.py`.
- PreToolUse approval guard: `bin/fm-discord-pretool-check.sh`.
- Approval ledger helper: `bin/fm-discord-approval.sh`.
- Stop hook marker cleanup: `bin/fm-discord-turn-clear.sh`.
- Skill: `.agents/skills/fm-discord-bridge/SKILL.md`.
- Launcher/check: `~/linux-config/dot_local/bin/executable_fm-firstmate-channels` deployed as `~/.local/bin/fm-firstmate-channels`.

## State and delivery contract

- Credentials/access remain outside Git at `~/.claude/channels/discord/.env` and `access.json` mode `0600`.
- Inbound messages are recorded at `state/discord-inbox/<message_id>.json` as `received`, then updated to `replied` with `outbound_message_id` (and `outbound_message_ids` for chunks). The plugin never writes to `state/.wake-queue`; the Claude channel notification alone wakes or steers the single session.
- `state/discord-seen.json` keeps a rolling 500-message ID set. Messages older than `server_start_time - 30s` are ignored to avoid replay.
- Outbound `reply` calls deduplicate by `reply_to` using the inbox record and deterministic Discord nonces.
- `state/discord-approvals.json` stores single-use approval requests. Owner replies `APPROVE <id>` or `DENY <id>` from the allowlisted ID; the server updates the ledger without waking Claude for the pure approval reply.
- `state/discord-turn.active` is written on forwarded Discord input and cleared by the Claude Stop hook. General repo edits are gated only while this marker exists; sensitive-path writes and destructive Bash commands are always gated.
- All tools enforce the allowlisted chat/channel. Outbound attachments and thread creation are disabled. `fetch_messages` is limited and filtered to owner/bot messages. Fenced code blocks over 10 lines are stripped, and any non-zero or timed-out privacy filter aborts the send.

## Model and context rules

- Coordinator: Claude Sonnet/Haiku 5.5 low, compact context target `<50k`.
- Opus 5.5: explicit single-shot architecture/slicing only, 1–3 turns, before 15:00 America/Toronto; primary stays Sonnet.
- Workers: `opencode-go/deepseek-v4.1-flash`, `$0` `opencode/deepseek-v4.1-flash-free` for explore/search/fallback.
- Globally `zai-coding-plan/glm-5.4` (`low`) only in Toronto off-peak for slices `<=15` turns and `<50k` context, or vision.
- At ~48k context tokens, summarize locally and ask Kevin to `/compact` or rotate to a fresh conversation.

## Daily pre-night health check

`bin/fm-discord-healthcheck.py` runs daily at 16:00 America/Toronto through the user timer `fm-discord-healthcheck.timer` (source under `linux-config/dot_config/systemd/user/`). It verifies the old Codex service is inactive, the Claude primary lock has the plugin args, the plugin server heartbeat is fresh and connected with one process, required hooks/files exist, and the bot REST API/owner DM is reachable. On failure it sends one private Discord DM directly through the bot REST API, bypassing Claude/the Gateway, plus a desktop fallback when available. Healthy runs are silent and record `state/discord-health.json`. Use `--test-alert` to verify the direct bot alert path, or `--skip-discord --no-notify` for offline checks.

## Setup and verification

1. Run plugin validation: `claude plugin validate /home/kevin/coding/firstmate/plugins/fm-discord`.
2. Run focused tests: `bash /home/kevin/coding/firstmate/tests/fm-discord-channel.test.sh`.
3. Check/launch via `fm-firstmate-channels status` and `fm-firstmate-channels launch --resume`; keep `systemctl --user is-active firstmate-discord-bridge.service` inactive/disabled.
4. Verify idle wake, mid-turn steer, correlated replies, approval gating, privacy refusal, and no duplicate sends from the live owner DM.
