# Jarvis reader jump: link-post backlog across days

## Symptom

The Discord tweet dashboard's **Jump to unreacted** button always shows
"Jump temporarily unavailable". `journalctl --user -u jarvis-bridge` repeats
`Could not refresh unreacted tweet jump in channel 443954787038265344` every
five seconds. `cap.ts` drops the error object when forwarding the log, so the
cause was invisible in production.

Bot: channel `443954787038265344` (guild `430798446723727367`), timezone
`America/Toronto`, a private reader id, and SaucyBot (`647368715742216193`) as
the configured source.

## Root cause (live evidence, read-only probes)

1. `ReaderJump._scan` calls `channel.history(...)` (cap-reader.ts:385) and
   `channel.fetchMessage(...)` (cap-reader.ts:436). discord.js v14 `TextChannel`
   has neither, so the scan throws `TypeError: channel.history is not a function`
   before it can publish. Reproduced live with a temporary probe on the real
   channel.
2. The saved source is `647368715742216193` (SaucyBot), which has posted no
   messages since 2026-12-18 for this channel. Tweet links are posted by the
   channel's link poster account. So even a fixed scan would find nothing.
3. The reader reacts on Jarvis's preview reply to the link (the Jarvis bot),
   not on the link message. The current `eligible`/`_publish` model only looks at
   reactions on the source message, and it never maps replies to sources.
4. The scan window is today only, so older unreacted tweets are unreachable.

Queue measured live on 2026-12-21 over the newest 300 messages: 139 tweet posts,
11 unreacted, oldest unreacted `1584403250638229534` (2026-12-20 9:52 p.m.
Toronto), sitting right after the last tweet she reacted to.

## Decisions

- Track **link posts** (messages by the configured source that contain a tweet URL).
- Treat a post as reacted when the reader reacted on the link **or on a preview
  reply** to it; resolve the reply by `reference.messageId` during history scan.
- The jump opens the **preview reply** when one is known, otherwise the link post.
- Jump target is the **oldest unreacted post** (backlog queue), no longer limited
  to today. Bounded by `HISTORY_WINDOW_MESSAGES = 500` newest messages so a scan
  stays cheap; older tweets beyond the window are not tracked.
- Reader cache keeps its v1 schema and day marker but the day no longer
  invalidates it: a cache with the same channel/reader/source is reused across
  midnight and restarts. `previews` stay in memory (rebuilt by each scan) and are
  not added to the cache schema.
- A link post can have several replies (old bot preview plus Jarvis preview), so
  `previews` maps a source to an ordered list; a reaction on any of them marks it
  reacted, and the jump opens the newest preview.
- discord.js v14 exposes `reaction.users` as a `ReactionUserManager`, so the
  reaction check calls `users.fetch(...)` (falling back to a plain function for
  fakes); reading `users(...)` silently reported every preview as unreacted.
- Reaction states persisted as `true`/`false` are trusted on load; unresolved
  (`null`) and newly observed posts are resolved during the scan. The publish
  target chain is revalidated every 60 s, so the button always points at a
  message that is still unreacted.
- `/tweet_source` stays the moderator's choice; for this guild the live state is
  switched to the link poster so the button works (one-off state update, not a
  committed default).
- The dashboard label loses `today` because the queue is cross-day.
- A second button beside it, `Jump to today's last unreacted`, targets the oldest
  unreacted post from the current local day (`startOfLocalDay` snowflake bound).
  It reads `Nothing unreacted today` when only older backlog remains and
  `Jump temporarily unavailable` while a scan is incomplete or failing. The
  resolution loop stops once both segments have found their target instead of
  stopping at the first unreacted post.

## Checklist

- [x] Add `iterateHistoryBackwards` (newest-first `messages.fetch` pagination) to `cap-store.ts`.
- [x] Write failing tests first: scan with a messages-only fake channel, cross-day oldest unreacted, preview reaction map/unmap, link-only eligibility, cache round-trip.
- [x] Rewrite `ReaderJump` history scan on `iterateHistoryBackwards`; map previews; skip resolved states; `validateTarget` chain; bounded window.
- [x] Keep `savedCache` backward-compatible (legacy v1 cache with no `previews`).
- [x] Forward the scan error in `cap.ts` (`log: (message, error) => ...`).
- [x] Update `contract.md` and `docs/jarvis.md` reader/jump prose.
- [x] `bun test` in `dot_local/share/jarvis`; delete `reader-diag.local.ts`.
- [x] Add the `todayView()` second button and render both in one action row.
- [x] Write tests: today target prefers today's oldest unreacted, disabled label when only the older backlog is unreacted, two-component row.
- [x] Apply live: `refresh-config`, restart `jarvis-bridge`, set the guild's source to the link poster, confirm the button publishes `Jump to unreacted` with the oldest unreacted target.

## Verification evidence

- `bun test cap.test.ts` in `dot_local/share/jarvis`: 27 pass, 0 fail (new reader
  tests: cross-day backlog, all caught up, cache across midnight, preview event
  map/unmap, multi-preview reaction, discord.js reaction manager, backward paging).
  Whole suite: 280 pass, 1 skip, 0 fail.
- Red state observed before the fix: the new scan test failed with
  `expected true, received false` on a messages-only channel (`channel.history`
  missing from discord.js v14).
- Read-only refresh against a database copy of the live guild: 227 link posts,
  50 reacted, 14 unreacted, jump URL
  `https://discord.com/channels/430798446723727367/443954787038265344/1581866766815199383`
  (preview of the oldest unreacted post `1581866762419310696`, 2026-12-13 9:53
  p.m. Toronto).
- Live after restart: no `Could not refresh unreacted tweet jump` lines in
  `journalctl --user -u jarvis-bridge`; the sticky dashboard message
  `1584617042055667722` carries a `Jump to unreacted` button pointing at that
  same preview, enabled.
- `refresh-config` could not finish because an unrelated `.config/opencode` local
  change prompted for overwrite; the scoped `chezmoi apply ~/.local/share/jarvis`
  applied the jarvis files (diffs verified identical to repo sources).
- `bun test` after the second button: 283 pass, 1 skip, 0 fail (284 tests).
- Live dashboard message `1584617042055667722` rendered the enabled
  `Jump to unreacted` button pointing at
  `https://discord.com/channels/430798446723727367/443954787038265344/1581866766815199383`.

## Risks

- A persisted `true` can hide a reaction removed while the bot was offline until
  that post becomes the publish target (bounded: one scan cycle after restart).
- Tweets older than the 500-message window are outside the backlog.
- Preview replies deleted without a gateway event leave a stale jump URL until
  the next restart scan; live deletes are handled by `removed()`.
