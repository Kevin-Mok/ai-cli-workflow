# Jarvis tweet unfurl leaves native embed on original user message

## Symptom and impact

- After Jarvis unfurled a posted X/Twitter link, Discord still rendered its
  native embed on the original user message beside Jarvis's own reply.
- Reported example: message `1583664096828596406` in channel
  `443954787038265344`, content
  `https://x.com/ThatEricAlper/status/2133808230358790575?a=detyTA_aedvny8l8L_A&s=33`,
  posted at `2026-12-19T01:55:43.740Z`.
- Live REST check confirmed the message had `flags: 0` and 1 native embed,
  while Jarvis had replied with its own embed.

## Lookup before remediation

- Query: `Jarvis tweet unfurl original message embed`.
- Matches: `local-jarvis-tweet-unfurl-query-owner` was about missing replies for
  query-param links, not duplicate native embeds; other results were unrelated.
- Applicability decision: no prior remedy applied. Fresh code path inspection
  found `tweet-unfurl.ts` never calls `suppressEmbeds` on the source message.

## Evidence (2026-12-18, live)

- Reported message REST metadata: channel `443954787038265344`, flags `0`,
  embed count `1`, content is an X status URL with share query parameters.
- Nearby channel history showed Jarvis reply `1583664101203251299` referencing
  the source message with its own embed, while the source kept its native embed.
- `tweet-unfurl.ts` replies with embeds or a `fxtwitter.com` link but does not
  edit or suppress the original user message.

## Cause

The tweet-unfurl handler sent its reply and returned without suppressing embeds
on the trigger message. Discord therefore kept rendering the source link's
native preview beside Jarvis's reply.

## Remedy

Track whether each link produced a successful reply in `unfurlOne`; after the
link loop, if at least one reply succeeded, call `suppressEmbeds(true)` on the
source message. Missing reply, fetch failure, sensitive skip, capability
rejection, and thrown unfurl errors leave the source message untouched.
Suppression errors are non-fatal and log `tweet_suppress_failed` with the
message id and reason. Added unit and bridge e2e coverage, updated docs,
contract, smoke checklist, and deployed the runtime copy through
`refresh-config` with a `jarvis restart`.

## Verification

- RED: new unit tests failed before implementation with empty suppression calls
  for successful photo and video unfurls.
- GREEN: `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts` passed 70
  tests with 184 expectations; full `cd dot_local/share/jarvis && bun test`
  passed 221 tests, 1 skip, 0 failures, 1043 expectations across 11 files.
- Launcher suite `bash tests/scripts/executable_jarvis_test.sh` passed.
- `refresh-config` completed; repo and deployed `tweet-unfurl.ts` and
  `bridge.ts` matched byte-for-byte; bridge restarted online and `jarvis status`
  reported `state: active`.
- Live Discord REST PATCH with the bot token suppressed embeds on reported
  message `1583664096828596406`; readback showed `flags: 4` (SUPPRESS_EMBEDS)
  and `embeds: 0`, confirming bot permission to suppress another user's
  message. This directly cleaned up the reported example.
- No new live message was posted through the bridge handler during verification,
  because the available account is the bot and bot-authored messages are
  intentionally ignored; the e2e bridge test covers the `messageCreate` hook.

## Current status

Resolved and activated. Existing pre-fix messages other than the reported
example were not backfilled.

## Next steps

None required. If a future suppression fails in production, check the bridge
journal for `tweet_suppress_failed` and confirm the bot still has
`Manage Messages` in the affected channel.
