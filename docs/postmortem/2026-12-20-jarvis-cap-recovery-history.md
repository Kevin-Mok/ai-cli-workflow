# Jarvis cap recovery failed and day boundaries were wrong

## Symptom

After enabling `twitter-cap` on channel `443954787038265344`, the bridge
logged the same pair of warnings every 30 seconds:

```
cap: today's history recovery failed in channel 443954787038265344; saved counters kept; retrying in 30 seconds
Could not refresh unreacted tweet jump in channel 443954787038265344; retrying with 0 reacted posts checked
```

The saved counters stayed intact, so no messages were deleted, but startup
recovery never reconciled today's surviving messages.

## Impact

- Live tracking worked for new messages only; messages sent while the bridge was
  offline were not counted until a fix shipped.
- The unreacted jump refresh never completed, so the reader/source jump stayed
  stale.
- No data loss and no cap was enforced retroactively.

## Evidence

- `cap-recovery.ts` called `channel.history(...)`, a discord.py API. discord.js
  exposes `channel.messages.fetch(...)`; `history` is undefined, so the scan
  threw immediately.
- `cap-store.ts` already had a paginated `iterateHistory` helper for
  discord.js and test fakes; recovery simply bypassed it.
- A probe against the live channel with the bot token confirmed
  `ch.history is not a function`.
- A second probe showed `startOfLocalDay(2026-12-20T16:00Z, America/Toronto)`
  returned `2026-12-20T20:00Z` instead of `2026-12-20T05:00Z`.
  `utcForLocal` compared each iteration against the moving guess instead of the
  fixed wall-clock target, so it oscillated and settled a whole offset away.
- Postmortem memory lookup:
  `discord history recovery channel.history not a function` and
  `timezone conversion offset wrong utc` returned no applicable incident
  (closest matches covered bridge restart replay and chart labels). Recorded as
  no match, so a fresh reproducer was required.

## Root cause

Two defects in the ported twitter-cap code:

1. Recovery used a non-existent discord.js `channel.history` async iterator
   instead of `channel.messages.fetch` pagination.
2. `utcForLocal` used `asUtc - guess` instead of `asUtc - target`, so local
   midnight and next-midnight conversions were off by the timezone offset.

## Resolution

- Recovery now uses `iterateHistory(channel, { after, before, oldestFirst: true })`.
- Recovery failures log the underlying error message.
- `utcForLocal` keeps a fixed `target` and compares each guess against it.
- Regression tests added:
  - `resolves local day boundaries to the correct UTC instants` covers normal
    and DST transitions.
  - `recovers history through discord.js message pagination` uses only
    `messages.fetch` and real snowflake ids, and fails if the old path returns.

## Verification

- `bun test` in `dot_local/share/jarvis`: 262 pass, 1 skip, 0 fail (1367
  expects); `cap.test.ts` 17 pass.
- Strict tsc clean for the cap modules.
- Live restart logged
  `cap: recovered today's surviving messages in channel 443954787038265344; saved sent counts preserved`.
- Live DB counters match the dashboard: 29 tweets sent, 29 retained, cap 50.
- Guild `430798446723727367` registered all 9 `tweet_*` commands.

## Follow-up

- Watch the next local-midnight rollover in `America/Toronto` to confirm the
  corrected day boundary against the dashboard reset.
- Keep the standalone `twitter-cap-bot.service` disabled while Jarvis owns the
  channel.
