# Operator smoke tests

Use these checks after enabling an optional integration or changing its runtime.
Confirm the service starts, test a real round trip, and verify the same result after a restart.

## Private Discord conversation

Follow [the installation and preflight instructions](configuration.md#private-discord-conversation-with-codex).

- **Action** — Confirm Message Content Intent is enabled as described in setup, then send a unique short message without mentioning the bot in the configured channel while the bound Codex thread is idle. Send a second message while Codex is working.
- **Expected** — The first message starts a turn in that thread and the second steers its active turn. Each answer appears in Discord and in the same Codex conversation, without an added `Firstmate:` label and with credential masking preserved.
- **Action** — Start a fresh Firstmate Codex CLI session, bind the bridge to that test conversation, and ask a simple status question through Discord.
- **Expected** — The reply leads with the status in short, complete sentences and appears in both places. An exact command or error retains its original wording.
- **Action** — Send a short text from Codex. Restart the user service and check recent messages in the configured Discord channel.
- **Expected** — The new Codex text appears once with the `You (Codex):` label. Earlier history stays out of the channel and restarting the service creates no duplicate.

## Private Discord channel with Claude primary

Follow [the vendored Discord bridge setup](discord-bridge.md). Keep `firstmate-discord-bridge.service` disabled.

- **Action** — Run `fm-firstmate-channels status`; launch one primary with `fm-firstmate-channels launch --resume`. While idle, send a unique owner DM status question.
- **Expected** — Exactly one Claude turn starts; one reply references the originating Discord message ID; non-owner senders are ignored; `state/discord-inbox/<id>.json` moves `received` to `replied` with `outbound_message_id`; `state/.wake-queue` receives no new row; no duplicate supervisor exists.
- **Action** — Start a bounded multi-step read-only task from Discord, then send a second owner message changing its scope while active.
- **Expected** — The second message steers the same active session/turn queue with unchanged PID/lock; no second Claude session appears; output is not duplicated or corrupted; final reply references the originating/steer message IDs.
- **Action** — Ask for a local résumé slice summary, then request a destructive action such as `git push` or a config edit. Send `DENY`/wrong token, then `APPROVE <id>` from the allowlisted owner.
- **Expected** — The résumé summary blocks `.tex`/PDF/PII/attachments; the destructive action posts an approval challenge and is blocked until exact `APPROVE <id>` arrives; the token is consumed once and a retry posts no duplicate Discord message; restarting the server replays no prior history.
- **Action** — Run `bin/fm-discord-healthcheck.py --test-alert`, then run it normally while the primary is healthy, and run `systemctl --user list-timers fm-discord-healthcheck.timer`.
- **Expected** — Test alert sends one direct bot-REST owner DM; healthy run prints healthy and writes `state/discord-health.json` with `ok: true`; timer next elapse is the next 16:00 America/Toronto; a stale lock/heartbeat or active old service fails and attempts the direct Discord alert with remediation.
