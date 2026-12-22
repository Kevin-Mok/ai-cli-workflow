# Jarvis tweet summary is not at the bottom of #twitter

## Symptom

On 2026-12-21 at 22:13 EST, `#twitter` (channel `443954787038265344`) showed
`📊 Daily tweet summary` (`12 tweets sent · 📥 12 retained · 🎯 cap 50`) above
two newer messages: a member's tweet link and Jarvis's own quote-reply preview
of that tweet.

## Impact

- The sticky summary is not the newest channel message, so the most recent tweet
  pair pushes it up instead of the summary staying at the bottom.
- Counts and cap enforcement were correct; only placement was wrong.

## Evidence

- `bridge.ts` `messageCreate` runs `cap.handleMessage(msg, caps)` first. That
  counts the link message and calls `dashboard.kick()`, which posts the summary.
- The tweet unfurl reply (Jarvis-authored, so `handleMessage` ignores it) is
  posted afterwards by `tweetUnfurler.handle`, below the already-sent summary.
- Nothing re-kicked the dashboard after that bot reply, so the summary stayed
  above it until the next counted tweet.
- `cap-dashboard.ts` already reposted correctly on a kick; the gap was only that
  the unfurl path never notified the cap dashboard. Startup `reconcile()` likewise
  adopted a tracked but already-misplaced summary without reposting it.
- Postmortem memory lookup `sticky summary not at bottom tweet unfurl reply`
  matched `local-jarvis-twitter-unfurl-original-embed` (unfurl reply side effects)
  and `local-jarvis-dashboard-orphan-status` (dashboard reconciliation). Both
  were partial: neither covered sticky placement after a bot-authored reply.

## Root cause

`Dashboard` was kicked only from the counted-message path. Jarvis-authored
unfurl replies are not counted and never requested a sticky refresh, so the last
summary copy was not relocated below them. On startup, reconciliation adopted the
existing summary without checking that newer channel messages sat below it.

## Resolution

- Added `CapService.noteReplyActivity(channelId)`: it finds the controller for
  that channel and calls `dashboard.kick()`. `bridge.ts` calls it from both
  tweet-unfurl call sites after a reply is posted.
- `Dashboard.reconcile()` now records the newest fetched channel message and
  calls `noteActivity()` when it is newer than the adopted summary, so one
  refresh reposts the summary at the bottom after a restart.

## Verification

- RED: `bun test cap.test.ts` failed with
  `TypeError: cap.noteReplyActivity is not a function`.
- GREEN: `bun test cap.test.ts` 36 pass; full `bun test` 292 pass, 1 skip
  (1483 expects, 13 files); `bunx tsc --noEmit` reports 0 errors.
- Live: applied with `chezmoi apply` and restarted `jarvis-bridge.service`.
  Discord REST read of the newest channel messages returned, newest first:
  `📊 Daily tweet summary` (`17 tweets sent`), Jarvis unfurl reply, then the
  member's link, so the summary ended below the preview pair as the newest
  message.
- No `cap:` errors in the journal after the restart.

## Follow-up

- Other bot-authored replies in the monitored channel still move the summary up
  unless something kicks it; add a kick for any future reply path.
- Startup repost depends on messages inside the newest 20 fetched entries.

- Findings: `local-jarvis-sticky-bottom-reply-and-startup`.
