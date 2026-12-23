# Jarvis Tweet Unfurl: Quote the Parent of a Reply

## Purpose and observable outcome

A posted X/Twitter link to a **reply** (a comment) currently unfurls only the
comment text. The original post it answers is invisible, so a comment like
`And Natasha Romanoff` reads out of context. Make the unfurl render the parent
post in the same quoted block used for quote tweets.

Observable outcome: posting
`https://x.com/witt_mantri/status/2135322198999257279` in a `tweet-unfurl`
channel produces one reply embed whose description is the comment text, then a
blank line, then `> **Replying to Dinkleberg (@JoshHansen25)**` and the parent
text with every line prefixed by `> `.

## Scope

In scope (`dot_local/share/jarvis/tweet-unfurl.ts`, its test, docs):

- Detect `replying_to` + `replying_to_status` on an unfurled tweet.
- Fetch that parent once through the existing FxTwitter client.
- Render it as a `Replying to` quote block below the reply text, mirroring the
  existing `Quoting` block for quote tweets.
- Translate a non-English parent through the existing translation path and mark
  it `Translated from {Language}` inside the block.
- Fail open: a failed parent fetch, a private/deleted parent, or a
  `possibly_sensitive` parent in a non-age-restricted channel leaves the old
  reply-only embed and logs one event.

Out of scope:

- Owner messages that carry extra text next to a link keep the agent path
  (`isOnlyTweetLinks` is unchanged in `handle`).
- Parent media is not attached or embedded; only its text is quoted.
- Quotes of quotes, self-replies, and reply chains deeper than one level.
- `tweet.quote` (an actual quote tweet) keeps precedence and suppresses the
  `Replying to` block when both are present.

## Steps

- [x] Add `Replying to` quote support to `composeDescription` via
      `replyParent` / `replyParentTranslated` options (shared
      `composeQuoteBlock`).
- [x] Add parent lookup in the unfurler for both description paths (text/photos
      and translated video), logging `tweet_reply_parent_failed` and
      `tweet_reply_parent_sensitive_skipped`.
- [x] Unit tests: quote block text and order, no block without reply fields,
      quote-tweet precedence, fetch failure fail-open, sensitive parent skip,
      translated parent block, and the live `witt_mantri` shape.
- [x] Update `docs/jarvis.md` (tweet unfurling), `docs/jarvis-smoke-tests.md`
      (row 63) and `contract.md` constraints.
- [x] Run `bun test tweet-unfurl.test.ts` plus the bridge suite, apply live with
      `refresh-config`, restart the bridge.

## Verification evidence

- `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts` — 81 pass, 0 fail
  (RED first: 6 new tests failed before the implementation).
- `cd dot_local/share/jarvis && bun test` — 304 pass, 1 skip, 0 fail.
- Live API shape confirmed: `api.fxtwitter.com/witt_mantri/status/2135322198999257279`
  returns `replying_to: JoshHansen25`, `replying_to_status: 2135175396895150148`.
- `chezmoi apply ~/.local/share/jarvis/tweet-unfurl.ts`: live file now matches
  the repo source (`diff` empty).
- `jarvis restart`: `state: active`; journal shows `jarvis bridge online` at
  22:05:30 with command sync and no unfurl errors.
- Read-only live check against FxTwitter for the real link prints:
  `[@JoshHansen25](https://twitter.com/JoshHansen25) And Natasha Romanoff`,
  then `> **Replying to Dinkleberg (@JoshHansen25)**` and the parent text
  prefixed with `> `.

## Risks

- Extra FxTwitter API call per reply link: bounded to one per unfurl and served
  from the client's existing per-process cache on repeats.
- Description growth can push past 4,096 characters and hit the existing link
  fallback; acceptable and already tested behavior.
- Relaying a parent marked sensitive must not bypass the existing age gate.

## Verification

- `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts`
- `cd dot_local/share/jarvis && bun test`
- `jarvis doctor --plain` after `refresh-config` and `jarvis restart`
