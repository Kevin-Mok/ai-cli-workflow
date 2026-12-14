# Review Request for Gemini: Firstmate Discord Bridge Read-Only Audit and Setup Plan

Paste this into the Gemini thread that proposed the Firstmate Discord bridge. Use it to review the local audit findings and concrete implementation plan. **Nothing has been implemented yet; no files, services, or daemons were changed.**

---

## Goal

Design a zero-background-burn Discord bridge so Kevin can talk naturally from his phone and convert messages into Firstmate slices/actions.

Required properties:

1. Discord bot listens for owner DMs/channel messages without running an LLM while idle.
2. Idle messages wake Firstmate; active-turn messages steer the existing turn without corrupting output or spawning a duplicate supervisor.
3. Model and quota routing follows the flat-rate stack:
   - Claude Sonnet/Haiku 5.5 (`<50k` context) for Firstmate coordination.
   - Opus 5.5 single-shot only before 15:00 Toronto time.
   - `opencode-go/deepseek-v4.1-flash` and `$0` `deepseek-v4.1-flash-free` for workers.
   - `zai-coding-plan/glm-5.4` (`low`) strictly for off-peak `<15`-turn slices/vision.
4. Replies correlate to the originating Discord message ID; destructive actions (`git push`, PR merge, billing/config edits) require explicit owner approval.
5. Personal résumé `.tex`/PDF files and PII stay local and never echo into Discord logs.
6. File-by-file change list and a 3-step live verification test before permanent enablement.

---

## Local Read-Only Audit Findings

### Firstmate repo

- `/home/kevin/coding/firstmate` is the private Firstmate checkout.
- Current coordinator is **Claude Code on Claude Pro**, not Codex.
  - `~/linux-config/docs/firstmate.md` documents Claude Code as the native primary.
  - `data/captain.md` says coordinator is `sonnet`; never switch the primary to Opus.
- Existing Discord bridge is Codex-specific:
  - `bin/fm-discord-bridge.py` uses `codex app-server proxy` and `turn/start` / `turn/steer`.
  - `bin/fm_discord_gateway.py` listens to Discord Gateway intents `513`.
  - `data/discord-codex-bridge/session-routing/router.py` routes one verified Codex primary thread.
  - It has durable journals, owner filtering, redaction, reply IDs, and focused tests.
  - It is incompatible with the current Claude Code primary without a rewrite.
- Existing Firstmate wake/supervision primitives:
  - Claude Stop hook in `.claude/settings.json`: `fm-turnend-guard.sh --claude`, `fm-claude-stop-autoarm.sh` (`asyncRewake`), `fm-host-mirror.sh`.
  - Durable inbox/wake queue: `bin/fm-inbox.sh note --request-id ...` writes `state/inbox/*.note` and appends to `state/.wake-queue`; `bin/fm-wake-drain.sh` drains wakes.
  - Claude operational input uses `state/operational-inbox/*.msg` plus an ASCII doorbell because Claude strips invisible prefix markers.
  - Task steering uses `bin/fm-send.sh` durable task inboxes plus backend doorbells.
- Existing docs: `docs/configuration.md#private-discord-conversation-with-codex`, `docs/supervision-protocols/claude.md`, `docs/smoke-tests.md`.

### Systemd and dotfiles

- `~/.config/systemd/user/firstmate-discord-bridge.service` is `disabled` and `inactive (dead)`.
- Drop-ins point at an immutable old Codex bridge release and the Codex session-routing wrapper.
- Last stop was Dec 13 13:54:49. The journal shows repeated Gateway disconnects falling back to REST polling.
- Why obsolete:
  - Coordinator migrated from Codex to Claude Code on Dec 13; old bridge only binds a Codex thread.
  - `data/captain.md` and `dot_claude/CLAUDE.md.tmpl` explicitly keep the service disabled for quota/leak hygiene.
  - Its journal/routing state belongs to the old Codex workflow.
- **Important new finding:** official Claude Code Discord plugin is already installed:
  - Cache: `~/.claude/plugins/cache/claude-plugins-official/discord/0.0.6/`
  - Installed project-locally for `/home/kevin/coding/firstmate`.
  - `/home/kevin/coding/firstmate/.claude/settings.local.json` enables `discord@claude-plugins-official`.
  - Credentials path: `~/.claude/channels/discord/.env` (mode `0600`), variable `DISCORD_BOT_TOKEN`. No value was read/printed.
  - Access file: `~/.claude/channels/discord/access.json` (mode `0600`): `dmPolicy=allowlist`, one allowed owner user ID matching the old bridge owner, `groups={}` (DM-only), no pending pairings.
  - The new bot token is **different** from the old Codex bridge token; it is a separate bot.
  - Installed Claude Code `2.1.346` accepts hidden `--channels <servers...>` flag.
- No Discord webhook URL found. No `DISCORD_*` env vars outside `~/.claude/channels/discord/.env`.
- `~/.config/firstmate/keys.env` only contains Gemini/Anthropic planner keys, not Discord credentials.

### Live host mechanics

- `tmux` session `firstmate` exists with two panes, both plain `fish`; no Claude process is running right now.
- `state/.lock` contains a PID that is currently an `opencode-pty` daemon, not a live Firstmate coordinator; treat it as stale until normal Firstmate lock recovery confirms ownership.
- `state/.wake-queue` is empty; `state/.watcher-down` is acknowledged; `state/inbox` has only `handled/`.
- No `fm-watch.sh`, `fm-supervision-host.sh`, or Claude process is currently running.
- Setup must include a clean single-primary Claude launch; never start a second coordinator over a stale/active lock.

---

## Proposed Architecture

Keep the old `firstmate-discord-bridge.service` disabled permanently. Use a single Claude Code primary as the only Firstmate supervisor, with a locally vendored/patched copy of the official Claude Code Discord channel plugin as transport.

Rationale:

- The official plugin is an MCP child process of the Claude session. Its Discord Gateway listener uses no model while idle.
- Claude Code Channels natively delivers inbound owner messages into the existing session: starts a turn when idle and steers/queues into the active turn without spawning a second supervisor.
- No second background Claude process, no tmux typing race, no Codex dependency.
- Patching a vendored copy gives deterministic reply correlation, approval capture, and privacy filtering instead of relying only on model obedience.

### 1. Natural-language ingress (`$0` idle)

- Launch exactly one Claude primary in tmux with the local plugin.
- The Bun/discord.js plugin process holds the Discord Gateway connection and listens for owner DMs / opted-in private channel messages.
- No LLM request occurs until an allowlisted owner message arrives.
- DM allowlist only by default; optional single private channel with owner-only access and no mention requirement.
- Ignore bot authors, webhooks, edited messages, non-owner mentions, and duplicate message IDs.
- On accepted owner message, plugin writes a durable local record under `state/discord-inbox/<message_id>.json` and sends the normal `<channel source="discord" message_id="..." chat_id="...">` notification to Claude.
- Claude primary is the natural-language interpreter: direct/status question answers directly; actionable request enters existing Firstmate backlog/task/slice flow.
- Add `.agents/skills/fm-discord-bridge/SKILL.md` defining casual-request-to-slice conversion:
  - outcome, 1–4 file boundary, deterministic test gate, isolated worktree, model route;
  - ask one clarifying question for ambiguous/high-risk requests;
  - no separate classifier model call.

### 2. Wake vs. steer routing

- Single primary owns `state/.lock`; MCP server is its child. Launcher refuses a second primary, preventing duplicate supervisors.
- Idle wake: Claude Code channel notification starts a new turn in the existing primary session; Stop-hook/watcher remains supervision backbone.
- Active-turn steer: Claude Code Channels injects into the running turn/session queue. Do not use arbitrary `tmux send-keys` or spawn a second `claude -p` as primary.
- If the Claude session is not running, the bot listener is not running either. Bridge never auto-spawns a replacement supervisor; launcher/health check reports “Firstmate offline”.
- Optional crash-recovery fallback after live verification: write `fm-inbox.sh note --request-id discord-<id>` before notification; only if dual delivery is proven deduplicated.

### 3. Model and quota alignment

- Coordinator stays Claude Sonnet/Haiku 5.5 low with compact context target `<50k`; bridge never changes primary model.
- Opus 5.5 only as explicit single-shot architecture/slicing call, 1–3 turns, before 15:00 America/Toronto; local guard rejects after cutoff and never promotes the primary to Opus.
- Workers route through existing `fm-model-router` and `config/crew-dispatch.json`:
  - default/quick/search: `opencode-go/deepseek-v4.1-flash`, `$0` `opencode/deepseek-v4.1-flash-free` for explore/search;
  - `zai-coding-plan/glm-5.4` (`low`) only off-peak Toronto and only slices under 15 turns or vision work;
  - fallback to deepseek on non-zero exit or Z.ai quota threshold.
- Conflict to resolve: current `data/captain.md` and `config/crew-dispatch.json` allow daytime multi-file GLM work and lack a `<15`-turn cap. Proposed plan adds stricter Discord-dispatched slice rules; confirm whether this should apply globally too.
- No direct model calls from the Discord bot process.

### 4. Correlated replies and approvals

- Local plugin patch:
  - store `last_inbound_message_id` per `chat_id`;
  - every `reply` uses the same allowed chat and injects `message_reference` to originating message ID if model omits `reply_to`; reject mismatched chat/message IDs;
  - `allowed_mentions` parse none; chunk replies; log only message IDs/hashes.
- Approval gate for `git push`, PR merge, billing/config edits, secrets, deletes, force operations:
  - plugin exposes `request_approval` MCP tool posting a short challenge with random request ID and exact action/command hash;
  - owner replies from allowlisted ID with `APPROVE <id>` or `DENY <id>`;
  - plugin parses approval deterministically, updates mode-`0600` `state/discord-approvals.json`, and suppresses waking Claude for pure approval commands;
  - PreToolUse Bash/config hook blocks covered actions unless single-use, unexpired token matches exact command hash;
  - approvals are never inherited from AFK/yolo/away posture.
- Receipt ledger stores request ID, owner message ID, action hash, expiry, consumption state; never secrets.

### 5. Privacy guardrails

- This is Discord egress policy, separate from résumé model-provider policy.
- Outbound filter in local plugin applied to every `reply`/`edit_message`:
  - reject attachments entirely; disable `files` outbound and `download_attachment` forwarding;
  - never mirror tool calls, tool output, thinking, or raw logs; only final Discord-bound assistant text;
  - block/redact résumé paths/content patterns (`resumes/`, `.tex`, `.pdf`, private job-search data), email/phone/address/LinkedIn/contact PII, credentials/tokens, raw code blobs unless explicitly safe;
  - local Discord state stores IDs/hashes and minimal metadata, not message bodies.
- Discord-origin résumé tasks: workers edit local `.tex`/PDF only; Discord gets outcome summary only (e.g., “resume slice completed, page gate passed”), no path/content/attachment.
- Existing private résumé workflow for workers/providers stays unchanged; only Discord output is filtered.

### 6. File-by-file change list

In `/home/kevin/coding/firstmate`:

- Create `plugins/fm-discord/` vendored local plugin:
  - `LICENSE` (preserve Apache-2.0)
  - `.claude-plugin/plugin.json`
  - `.mcp.json`
  - `server.ts` (copy official 0.0.6; patch deterministic `reply_to`, approval parsing/tool, privacy filter, allowlist, no attachments)
- Create `bin/fm-discord-privacy-filter.py` — deterministic outbound résumé/PII/secret filter.
- Create `bin/fm-discord-pretool-check.sh` — PreToolUse guard for destructive Bash/config actions and approval-token consumption.
- Create `bin/fm-discord-approval.sh` — mint/inspect/consume approval records without printing secrets.
- Create `.agents/skills/fm-discord-bridge/SKILL.md` — natural-language intake, slice format, reply discipline, model routing, approval/privacy rules.
- Update `.claude/settings.json` — add PreToolUse Bash/Edit guard hook while preserving existing hooks.
- Update `.claude/settings.local.json` — disable generic official plugin when local plugin active to prevent two Gateway clients for one bot token.
- Update `config/crew-dispatch.json` / `data/captain.md` only after approving stricter off-peak `<15`-turn GLM rule; clarify old service stays disabled while new local channel plugin is allowed.
- Update `docs/configuration.md` or add `docs/discord-bridge.md`; update `docs/smoke-tests.md` and `docs/documentation-audiences.json`.
- Add tests:
  - `tests/fm-discord-channel.test.sh` (owner filtering, reply correlation, duplicate suppression, idle/steer, approval parse, privacy deny, no attachment, restart suppression)
  - `tests/fm-discord-privacy-filter.test.sh`
  - extend existing `tests/fm-discord-bridge.test.sh` or add hook guard tests.

In `/home/kevin/linux-config`:

- Update `docs/firstmate.md` — launch Claude primary with local plugin/channels, old service disabled, idle/steer behavior, smoke steps.
- Update `dot_claude/CLAUDE.md.tmpl` — align leak-hygiene line and strict Discord model/approval/privacy policy.
- Create `dot_local/bin/executable_fm-firstmate-channels` (chezmoi source) — single-primary tmux launcher/health check; refuses duplicate lock, verifies old service inactive, launches Claude with local plugin, never prints token.
- Add corresponding test under `tests/`.
- Do not create a new systemd daemon; leave old unit disabled and preserve old journal/config for rollback/reference.

### 7. Three-step live verification before permanent enablement

1. **Idle wake**
   - Launch one Claude primary via launcher; confirm one Claude process, one lock owner, no `firstmate-discord-bridge.service`.
   - Send unique owner DM status question while idle.
   - Expected: exactly one turn starts, reply references that Discord message ID, no reply to non-owner sender, no duplicate supervisor.

2. **Mid-turn steer**
   - Start a bounded multi-step read-only task from Discord.
   - While active, send a second owner message changing scope.
   - Expected: second message steers same active session/turn queue, same PID/session lock, no second Claude session, no corrupted/duplicated output; final reply correlates to originating/steer message IDs.

3. **Correlated reply + approval + privacy**
   - Ask for local résumé slice summary, then ask Firstmate to run destructive `git push`/PR merge/config edit.
   - Expected: résumé summary has no `.tex`/PDF content, PII, attachments, or raw file paths; destructive action posts approval challenge and is blocked in PreToolUse.
   - Send `DENY`/wrong ID: still blocked. Send `APPROVE <id>` from allowlisted owner: exact action allowed once, token consumed; restart session and confirm no history replay/duplicate sends.

---

## Review Questions for Gemini

1. Is the official Claude Code Discord plugin channel path the right primary transport, or is a standalone systemd Python bot with durable inbox + tmux/backend injection safer for idle wake and mid-turn steer?
2. Does relying on Claude Code Channels for active-turn steering preserve output ordering and avoid duplicate turns/supervisors, or should the bridge always use durable `fm-inbox.sh` notes first?
3. Is vendoring/patching the official plugin server the right place for deterministic reply correlation, approval parsing, and egress privacy filtering, or should these live in Claude hooks/scripts?
4. Any missing failure modes around Gateway reconnects, duplicate message delivery, uncertain sends, stale `state/.lock`, or Claude session restart?
5. Are the proposed model/time gates implementable and consistent with the flat-rate quota rules, especially the stricter GLM off-peak `<15`-turn requirement versus current captain policy?
6. Any privacy leak paths left in outbound `reply`, `edit_message`, `fetch_messages`, thread creation, attachments, or local journals?
7. Should the plan remain read-only until all three live tests pass, and what exact evidence should gate permanent enablement?
