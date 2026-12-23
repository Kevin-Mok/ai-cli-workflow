# Jarvis marked a human chat reply as an unreacted tweet

**Status: verified_fix** — fix implemented, unit-proven, and applied live.

## Symptom

On 2026-12-22 at 16:55 EST, the `Last today` reader jump in `#twitter`
(channel `443954787038265344`) pointed at message `1585053126950523034`, a
human reply ("He also did stock photos") by the reader account `heleners` under `Big B ISWARMAX...`'s chat message `wtf`
(`1585052905935872203`). The chat message has no tweet link, so neither it nor
the reply is a tweet.

## Impact

- The oldest-unreacted jump URL targeted a non-tweet human reply, so the reader
  was asked to react to chat instead of the source's tweets.
- The reader cache persisted `1585052905935872203 -> false` as a tracked post.
- Reactions on human replies could also advance the source post, hiding a real
  unreacted tweet.

## Evidence

- Live fetch of `1585053126950523034`: author `heleners` (reader account),
  `reference.messageId` = `1585052905935872203`, type 19, no reactions.
- Live fetch of `1585052905935872203`: author `pistolfist.eth` (tweet
  source), content `wtf`, type 19, no tweet URL.
- Guild `430798446723727367` reader cache contained
  `["1585052905935872203", false]` while `1585053126950523034` was absent
  (preview replies are not persisted).
- `cap-reader.ts` mapped preview replies from any non-source author, including
  humans. During the 500-message history scan, that preview made the plain
  `wtf` chat message pass `eligible()` via `this.previews.has(mid)`, creating
  the false post and publishing the reply as its jump target.

Postmortem lookup: `search "tweet preview reply unreacted reader"` matched
`ext-reader-retry-progress` (retry pacing; not applicable) and
`local-jarvis-sticky-bottom-reply-and-startup` (dashboard placement; related
only). No recorded finding covered reader eligibility, so a fresh reproducer
was used.

## Root cause

`observe()` and `_scan()` remembered any reply whose author was not the
configured tweet source as a tweet preview. A human chat reply under a non-tweet
message therefore turned that message into an eligible "tweet post", and
`reaction()` mapped reactions on that human reply onto the false post.

## Resolution

- `cap-reader.ts` now remembers and scans only bot-authored preview replies
  (`message.author.bot === true`); human replies are ignored.
- Reactions on human replies no longer resolve to a source post.
- Added RED-first regression tests
  `does not count a chat reply as a tweet preview` and
  `does not map a reaction on a human reply onto the source tweet`.
- `contract.md` now states that only bot preview replies are mapped.

## Verification

- RED: `bun test cap.test.ts -t "chat reply as a tweet preview"` failed with
  `expect(receiver).toBe(false)` / `Received: true` on `reader.posts.has(chat.id)`.
- GREEN: `bun test cap.test.ts` 39 pass, 0 fail; full `bun test` in
  `dot_local/share/jarvis` 295 pass, 1 skip, 0 fail (296 tests, 13 files).
- Live: applied via scoped `chezmoi apply`, restarted
  `jarvis-bridge.service`, ran `jarvis test claude` and `jarvis test opencode`.

## Next steps / limits

- The next reconciliation drops `1585052905935872203` from the live reader
  cache because it is no longer eligible; confirmed by re-reading the cache
  after the restart and one scan.
- Legacy human replies already persisted only as previews were never stored,
  so no migration is needed beyond the rescan.
