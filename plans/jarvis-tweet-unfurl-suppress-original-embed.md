# Jarvis Tweet Unfurl: Suppress Original Message Embeds

## Purpose and observable outcome

After Jarvis successfully shows an unfurled tweet reply for a posted X/Twitter
link, Discord's native embed on the original user message is suppressed
(`SUPPRESS_EMBEDS`). Failures or skipped tweets leave the original message
untouched. Suppression errors are logged and do not fail the unfurl.

## Current context, relevant files, and scope boundaries

- Repo `/home/kevin/linux-config`; pre-existing untracked `os`, `subprocess`,
  `sys` were left untouched.
- Reported live message: `1583664096828596406` in channel
  `443954787038265344`, native embed present, `flags=0`.
- Code: `dot_local/share/jarvis/tweet-unfurl.ts`, tests
  `tweet-unfurl.test.ts`, `bridge.e2e.test.ts`.
- Docs: `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`,
  `dot_local/share/jarvis/contract.md`.
- Incident: `docs/postmortem/2026-12-18-jarvis-tweet-unfurl-original-embed.md`
  plus tracked postmortem-memory ledger/reference updates.
- Non-goals: no changes to tweet fetching, translation, reply content, agent
  routing, or Discord bot permissions.

## Assumptions and decisions

- Use discord.js `Message#suppressEmbeds(true)` on the source message; guard
  missing method for test fakes and swallow/log failures via
  `tweet_suppress_failed` with reason.
- Suppress once after at least one link in the message produced a successful
  Jarvis reply (including link replies and multi-part embeds).
- Silent failures, sensitive skips, capability rejections, and owner link+text
  agent turns do not suppress.
- Owner link-only messages that unfurl are suppressed too.

## Ordered implementation checklist

- [x] Record initial state, reported message metadata, and living postmortem.
- [x] Add RED unit/e2e tests for successful suppression, no suppression on
  failures/skips, suppression error handling, and bridge hook message.
- [x] Implement success tracking in `unfurlOne` and post-reply suppression.
- [x] Update docs, smoke checklist, and contract; finish postmortem + ledger.
- [x] Run focused/full tests, deploy runtime copy, restart bridge, live verify.
- [x] Commit and push per repo cadence, recording evidence and stat.

## Risks, edge cases, rollback points, protected dirty state

- Bot lacks Manage Messages: suppression fails; log and leave reply intact.
  Live REST readback confirmed the bot can suppress another user's message.
- Message deleted or too old: suppression fails; log and keep reply.
- Multi-link message: suppress after all links processed if any reply sent.
- Rollback: remove suppression helper/call and tests, revert docs/postmortem/
  plan, redeploy runtime copy, restart bridge.
- Preserve pre-existing untracked `os`, `subprocess`, `sys` untouched.

## Verification plan

- RED then GREEN: `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts`
  and full `bun test`.
- `bash tests/scripts/executable_jarvis_test.sh`.
- Deploy via `refresh-config`; compare repo/runtime files; `jarvis restart`;
  verify active and online.
- Live: suppress reported message through Discord REST and confirm
  `SUPPRESS_EMBEDS` flag (4) and zero embeds; live bridge posting is covered by
  e2e because only the bot account is available and bot-authored messages are
  intentionally ignored.
- Update postmortem ledger and run targeted check.

## Progress, verification evidence, and review notes

- RED focused tests failed with `suppressCalls=[]` for successful photo/video
  unfurls before implementation.
- GREEN focused: 70 pass, 184 expectations. Full `bun test`: 221 pass, 1 skip,
  0 fail, 1043 expectations across 11 files.
- Launcher suite: `all jarvis launcher tests passed`.
- `refresh-config` completed; deployed `tweet-unfurl.ts` and `bridge.ts` match
  repo; `jarvis restart` online and `jarvis status` active.
- Live REST PATCH on reported message `1583664096828596406` returned 200;
  readback showed `flags: 4`, `suppress_flag: true`, `embeds: 0`.
- Docs/contract/smoke/postmortem updated; postmortem-memory ledger and sources
  updated with reviewed report hash and targeted check executed.
