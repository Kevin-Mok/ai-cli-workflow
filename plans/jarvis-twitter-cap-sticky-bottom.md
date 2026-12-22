# Jarvis Twitter Cap: Sticky Bottom Dashboard

## Goal

Keep the `📊 Daily tweet summary` dashboard as the newest message in the
monitored channel with minimal delay after a counted message, then refresh its
text with the newest counts.

## Current behavior and gaps

- `Dashboard.refresh()` runs on the awaited `messageCreate` path, so each
  counted message blocks on Discord REST calls before the next message is
  counted.
- Relocation deletes the old dashboard first, then sends the new copy: a
  visibility gap plus two sequential round trips per new message.
- Every counted message queues another full delete+send cycle; bursts stack up
  under the per-channel create limit and the dashboard lands stale.
- Status edits always `fetch` the message first, adding a GET per edit.
- Delete/send failures throw `DeleteFailed` into `handleMessage`, which retires
  the guild's tracking.

## Change

1. `cap-tracker.ts`: track `latestMessageId` (max counted snowflake) so the
   dashboard can tell whether its copy is already below every counted message.
2. `cap-dashboard.ts`:
   - Add coalesced `request()`/`kick()` + `idle()`. `kick()` notes activity and
     starts at most one drain loop; messages arriving during a refresh collapse
     into one follow-up refresh.
   - Fast path order: send the newest dashboard copy first, then delete the old
     copies, then re-render once and edit the new copy with the newest counts
     when it already sits below the newest counted message.
   - Do not absorb activity (so the next refresh reposts) when messages arrived
     after our send.
   - Log non-404 delete failures and forget the id instead of throwing into the
     message handler.
   - Drop the per-refresh throttle on the fast path (drain already coalesces).
3. `cap.ts`: `messageCreate` uses `kick()` instead of awaiting `refresh()`;
   `tick`, raw reactions, and deletions use `request()`; cache sent dashboard
   message objects so edits skip the extra fetch.
4. Tests: sticky send-before-delete order, burst coalescing, newest-info edit,
   latest-id absorption.
5. Docs: contract sticky-ordering bullet, user smoke doc, manual smoke check.

## Verification

```bash
cd ~/linux-config/dot_local/share/jarvis
bun test cap.test.ts bridge.test.ts
bunx tsc --noEmit   # if configured, else bun build --no-bundle check via bun test
refresh-config     # apply live copy, restart jarvis-bridge.service
journalctl --user -u jarvis-bridge.service --since "-2m" --no-pager -o cat | grep "cap:"
```

Live: post a tweet link in the cap channel; dashboard appears below it fast,
then shows the updated count.

## Status: done

- `cd dot_local/share/jarvis && bun test` -> `265 pass, 1 skip, 0 fail` (12 files).
- `bun test cap.test.ts` -> `20 pass`, including "sticky dashboard placement":
  send-before-delete order, rebuilt copy after activity, and burst coalescing
  with the posted copy edited to `3 tweets`.
- `bun test bridge.test.ts` -> `93 pass, 0 fail`.
- Applied live with `chezmoi apply` and restarted `jarvis-bridge.service`; log
  shows `cap: recovered today's surviving messages in channel 443954787038265344; saved sent counts preserved`.
- Live state check: in guild `430798446723727367` the `status` row id
  `1584604067328696300` is below the newest `events` id `1584601645550149600`,
  so the sticky copy currently sits at the bottom.

## Risks

- A send failure leaves the old copy in place; retry happens on the next
  refresh.
- Chunk-count changes fall back to a full repost.
- Discord's per-channel create bucket still bounds repost rate; coalescing keeps
  at most one queued repost.

## Follow-up: unfurl replies and stale startup copy (2026-12-21)

Gap: the summary was kicked only by counted messages. Jarvis's tweet unfurl
preview is bot-authored and not counted, so it landed below the summary and
pushed the summary up until the next counted tweet.

- [x] RED: `bun test cap.test.ts` fails with
      `TypeError: cap.noteReplyActivity is not a function`.
- [x] `CapService.noteReplyActivity(channelId)` kicks the tracked channel's
      dashboard; `bridge.ts` calls it from both unfurl call sites after a reply
      is posted.
- [x] Startup reconcile notes activity when fetched channel messages sit below
      the adopted summary, so one repost fixes an already-misplaced copy.
- [x] Tests: reply-after-summary repost, untracked-channel no-op, stale-startup
      repost.
- [ ] Apply live, restart `jarvis-bridge.service`, confirm the summary is the
      newest channel message.

Verification: `bun test cap.test.ts` 36 pass; full `bun test` 292 pass, 1 skip;
`bunx tsc --noEmit` reports 0 errors.
