# Jarvis tweet unfurl ignores owner-shared X links with query parameters

## Symptom and impact

- After enabling `tweet-unfurl` in channel `443954787038265344`, the owner
  posted real X share links and Jarvis sent no reply while SaucyBot still
  unfurled them.
- Reported example: message `1583586817352016052` at
  `2026-12-18T20:48:38Z`, content
  `https://x.com/WholesomeMeme/status/2133716177658507324?a=Gx6J6sfB74e7LkMhng8&s=33`.
- Earlier owner share links in the same channel (`1583585646755446884` with
  `/video/1?a=...` and `1583585115966279730` with `?a=...`) also received no
  Jarvis reply.

## Lookup before remediation

- Queries: `Jarvis tweet unfurl owner link query`,
  `tweet unfurl no reply`.
- Matches: reviewed results included
  `local-jarvis-bridge-restart-drops-queued-prompts` (not applicable: bridge
  had been active since `15:37`, journal showed no restart, and this was a
  silent handler bypass rather than a queued turn lost on restart) and
  unrelated Discord/browser findings. No reviewed finding covered this link
  predicate.
- Applicability decision: no prior remedy applied; use a fresh reproducer
  against `isOnlyTweetLinks` and the owner handler path.

## Evidence (2026-12-18, live)

- Channel policy in `~/.config/jarvis/access.json` resolved to
  `capabilities: ["tweet-unfurl"]`; owner matched bot owner
  `100000000000000001` (synthetic); bridge service was `active`; deployed
  `tweet-unfurl.ts` matched repo.
- `TWEET_LINK_RE` matched the tweet path/media suffix but stopped before
  `?a=...&s=33`. `extractTweetLinks` returned 1 link, but
  `isOnlyTweetLinks` replaced only the path and left the query string, so it
  returned `false`.
- Owner path at `tweet-unfurl.ts` returned `false` for non-only-links; bridge
  fell through to the agent path, but channel policy lacked `agent`, so
  `bridge.ts` returned silently.
- Fresh reproducer before fix:
  - `https://x.com/WholesomeMeme/status/2133716177658507324?a=Gx6J6sfB74e7LkMhng8&s=33` -> `links=1 only=false`
  - `https://x.com/IShowSpeedHQ/status/2133800717580452341/video/1?a=FSsrt6p6fjuroONmNcU&s=33` -> `links=1 only=false`
  - `https://x.com/AnkanXplorer/status/2133528211921252795` -> `links=1 only=true`
- RED tests added for query/fragment-only messages, real share URL extraction,
  and the owner handler; the initial focused run failed 2 tests with
  `only=false` / `handled=false` as expected.

## Cause

`TWEET_LINK_RE` did not consume URL query or fragment suffixes. Owner-only
routing uses `isOnlyTweetLinks` to decide whether a message is links plus
whitespace; real X share links left a query suffix behind, so the owner message
was treated as link-plus-extra-text, fell through to the agent path, and was
silently ignored because that channel's resolved policy only included
`tweet-unfurl`.

## Remedy

- Extended `TWEET_LINK_RE` in `dot_local/share/jarvis/tweet-unfurl.ts` to
  consume optional `?query`/`#fragment` suffixes without accepting trailing
  text.
- Added regression coverage in `tweet-unfurl.test.ts` for real X share query
  strings, `/video/1?a=...` paths, fragments, and owner handler routing.
- Deployed the updated runtime copy to `~/.local/share/jarvis/tweet-unfurl.ts`
  and restarted `jarvis-bridge`.

## Verification

- Focused tests: `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts`
  passed 61 tests, 0 failures, 161 expectations.
- Full tests: `cd dot_local/share/jarvis && bun test` passed 174 tests, 0
  failures, 629 expectations across 6 files.
- Deployed source `/home/kevin/.local/share/jarvis/tweet-unfurl.ts` matched repo
  via `cmp`; `jarvis-bridge` was active with pid `751474`.
- Live runtime check in smoke channel `1583579563886387400`: owner posted
  `https://x.com/WholesomeMeme/status/2133716177658507324?a=Gx6J6sfB74e7LkMhng8&s=33`
  as message `1583588603878056189` at `2026-12-18T20:55:44.818Z`; Jarvis
  replied with message `1583588609817059469` at `20:55:46.234Z` containing the
  fxtwitter link and 1 embed.
- Logs after restart showed the bridge online and command sync with no
  `tweet-unfurl` errors.

## Current status

`verified_fix` at runtime scope; root-cause confidence `confirmed`. The exact
reported owner link format was live-verified in the smoke channel.

## Remaining limits

- Messages posted before the restart were not backfilled; only future messages
  are handled.
- The `/video/1?a=...` and fragment cases are covered by unit/regression tests,
  not separately live-posted in Discord.
- FxEmbed availability remains an external dependency for unfurl content.
