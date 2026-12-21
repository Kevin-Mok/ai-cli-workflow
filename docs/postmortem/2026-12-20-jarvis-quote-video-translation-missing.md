# Jarvis drops translations for a non-English tweet quoting a video

## Symptom and impact

- In a `tweet-unfurl` channel, a Jarvis reply to
  `https://x.com/aryawastakenn/status/2134594173655511103` showed only the
  original Turkish text and the quoted Portuguese text, without the English
  translations visible in X.
- Reported tweet: `@aryawastakenn` (`horiş`), Turkish text, quoting
  `@tuitacarlos` (`the amazing carlos`) with Portuguese text and a video.
- Expected embed translations from X:
  - Turkish: "No joke, if they’d woken Wanda up and told her Doom kidnapped her
    kids, the movie would’ve been over in 3 minutes."
  - Portuguese: "oh I forgot about that HAHAHAHAHAHAHA"

## Lookup before remediation

- Queries: `jarvis tweet translation twitter`,
  `Jarvis tweet unfurl translation quote video missing`.
- Matches: prior reviewed findings covered tweet-unfurl owner query parameters
  and suppressing the original Discord embed, but no finding covered missing
  translation on quoted-video tweets. The helper search for the new symptom
  returned no results.
- Applicability decision: no prior remedy applied; reproduce the missing
  translation against the actual FxEmbed payload and handler branching.

## Evidence (2026-12-20)

- `https://api.fxtwitter.com/aryawastakenn/status/2134594173655511103` returns
  `tweet.lang = "tr"`, no main media, and `tweet.quote.lang = "pt"` with a
  quoted video (`media.videos` populated).
- `classifyResponse` classified the tweet as `quote-video`.
- In `unfurlOne`, the `video`/`quote-video` branch sent the plain
  `https://fxtwitter.com/...` link whenever the kind was `quote-video`, before
  translating either text. The Discord/fxtwitter unfurl therefore showed the
  original text only.
- The same link shortcut also skipped translation when an English main video
  quoted non-English text.
- Fresh regression tests using the real FxEmbed payload failed before the fix:
  no translation calls were made and the reply was the plain fxtwitter link
  (RED).

## Cause

The video embed/attachment path was gated to non-English main videos only and
explicitly routed every `quote-video` tweet to the link reply. Link replies
cannot carry Jarvis's translated text, so any quoted video skipped translation
of both the main tweet and the quoted tweet.

## Remedy

- Treat `quote-video` like `video` for translation: use the translated embed
  plus attached MP4 whenever the main tweet or quoted tweet needs translation.
- Select the main video first, falling back to the quoted video, when probing
  MP4 variants against the guild upload limit.
- Added a real-payload regression fixture and tests for the reported Turkish +
  Portuguese quoted-video tweet and for an English main video quoting a
  non-English tweet.
- Updated `docs/jarvis.md` and `dot_local/share/jarvis/contract.md` to document
  translated quoted-video embeds.

## Verification

- RED regression tests failed before the fix with 0 translation calls and 70
  other tweet-unfurl tests passing.
- Focused tests: `cd dot_local/share/jarvis && bun test tweet-unfurl.test.ts`
  passed 72 tests, 0 failures, 201 expectations.
- Full tests: `cd dot_local/share/jarvis && bun test` passed 254 tests, 1 skip,
  0 failures, 1,274 expectations across 12 files.
- Applied the updated runtime files with scoped `chezmoi apply`; deployed
  `tweet-unfurl.ts` and `contract.md` matched the repo via `cmp` and SHA-256.
  Restarted `jarvis-bridge.service`; active with main PID `3414481`.
- Live runtime probe imported the deployed `tweet-unfurl.ts`, fetched the real
  reported tweet through FxEmbed, translated with the real 1214 translator, and
  downloaded the real quoted MP4. It produced one reply with both translated
  texts under `Translated from Turkish` and `Translated from Portuguese`, the
  quoted author block, a 1,735,503-byte `tweet.mp4`, and no failure logs.
- Live bridge probes `jarvis test claude` and `jarvis test opencode` both passed
  all turns with exit 0.

## Current status

`verified_fix` at runtime scope; root-cause confidence `confirmed`.

## Remaining limits

- Pre-fix Discord replies are not edited retroactively.
- FxEmbed availability and `opencode` translation success remain external
  dependencies; translation continues to fail open to original text.
