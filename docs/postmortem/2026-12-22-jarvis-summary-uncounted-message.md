# Jarvis tweet summary stayed above an uncounted channel message

**Status: verified_fix** — fix implemented, unit-proven, and applied live.

## Symptom

On 2026-12-22 at 10:27 EST, `#twitter` (channel `443954787038265344`) showed
`📊 Daily tweet summary` (`5 tweets sent · 📥 5 retained · 🎯 cap 50`, marked
edited) directly above a newer chat message from the tweet-source account
(`Big B ISWARMAX...`: three crying emojis, no tweet link). The summary did not
move to the bottom after that message.

## Impact

- The sticky summary sat above the newest channel message, so new chat text
  pushes it up instead of the summary trailing the channel.
- Counts and cap enforcement were unaffected; only placement was wrong.

## Evidence

- `cap.ts` `handleMessage` called `dashboard.kick()` only when
  `tracker.process` returned `true` (a counted message).
- `countsMessage()` returns `false` for the configured tweet source
  (`JARVIS_CAP_PISTOL_ID`) unless the content contains a tweet link, so that
  emoji message was never counted and never requested a sticky refresh.
- `Dashboard.refresh` treats activity changes as the only reason to repost
  (`moved = activity !== publishedActivity`); with no kick it took the
  edit-in-place branch, which matches the `(edited)` marker in the screenshot.
- Postmortem lookup `sticky dashboard below newest message discord` matched
  `local-jarvis-sticky-bottom-reply-and-startup` (counted-only kicks after
  bot-authored unfurl replies) and `local-jarvis-dashboard-orphan-status`.
  The first finding's stated limitation ("other ... paths still need the same
  kick") covers this case, but it did not record human uncounted messages.

## Root cause

The dashboard was kicked only from the counted-message path. The tweet source's
plain chat messages are deliberately not counted, so they never triggered a
repost and the summary stayed above them.

## Resolution

- `CapService.handleMessage` now calls `controller.dashboard.kick()` after every
  non-bot message in the monitored channel, counted or not. The coalesced
  refresh still sends one summary and deletes the old copy per drain pass.
- Added a RED-first regression test
  `moves the sticky summary below a channel message that is not counted`.

## Verification

- RED: `bun test cap.test.ts -t "not counted"` failed with
  `expect(received).toEqual(expected)` showing only one `send` instead of two.
- GREEN: `bun test cap.test.ts` 37 pass, 0 fail; full `bun test` in
  `dot_local/share/jarvis` 293 pass, 1 skip, 0 fail (294 tests, 13 files).
- Live after `chezmoi apply` plus `jarvis-bridge.service` restart
  (2026-12-22T15:32:56Z): the newest channel message is the summary
  `🐦 6 tweets sent · 📥 6 retained · 🎯 cap`, below the 15:27 chat message and
  the 15:29 tweet unfurl, so the stranded placement is gone. That repost came
  from startup reconcile; the new uncounted-message kick itself is still
  proven only by the unit test.

## Next steps / limits

- The next plain chat message in `#twitter` exercises the new kick directly.
- Each uncounted message now reposts the summary (send plus delete), matching
  the counted-message path. A sustained chat flood coalesces per drain pass but
  still costs one send per pass; watch for Discord message-create rate limits.
