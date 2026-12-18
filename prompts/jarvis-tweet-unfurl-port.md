# Port SaucyBot's Twitter/X embed feature into Jarvis, with auto-translation

This prompt has a build agent add tweet unfurling to the Jarvis Discord bridge:
a tweet link posted in an enabled channel gets a Jarvis reply that reproduces
SaucyBot's embeds, plus an English translation inside the embed when the tweet
is not in English. The agent ports the rules from SaucyBot's open source code,
checks them against live SaucyBot messages, writes tests first, then verifies
in a test channel and ships with docs.

## Goal

Add a "tweet unfurl" feature to the Jarvis Discord bridge. In enabled channels,
a user message with an X/Twitter status link gets a Jarvis reply that reproduces
SaucyBot's behavior, plus an English translation inside the embed when the tweet
is not in English. Ship it with tests, docs, and a live check in a test channel.

## Context (verified 2026-12-18)

- SaucyBot is open source: `Sn0wCrack/saucybot-discord`, branch `v2`, commit
  `3fe150a7d6`, MIT. Its Twitter feature is in
  `SaucyBot/Site/Twitter/FxTwitter.cs`,
  `SaucyBot/Library/Sites/Twitter/FxTwitterClient.cs`,
  `SaucyBot/Services/MessageManager.cs`, and `SaucyBot/Library/Constants.cs`.
  Read them at that commit:

      gh api -H "Accept: application/vnd.github.raw" "repos/Sn0wCrack/saucybot-discord/contents/<path>?ref=3fe150a7d6"

- SaucyBot does not call the X API. It calls the free, key-less FxEmbed status
  API: `GET https://api.fxtwitter.com/{screen_name}/status/{id}`. A valid tweet
  returns `application/json` shaped as `{code, message, tweet}` with `code` 200.
  A missing tweet returns HTTP 200 with an HTML page, so check the content type
  before parsing. JSON `code` can be 401 (`PRIVATE_TWEET`), 404 (`NOT_FOUND`),
  or 500 (`API_FAIL`). `tweet` carries `text`, `lang` (ISO 639-1, may be null),
  `author {name, screen_name, avatar_url, url}`, `replies`, `retweets`,
  `likes`, `views`, `created_timestamp`, `possibly_sensitive`, `media.all[]`,
  `media.photos[]`, `media.videos[]` (`type` is `video` or `gif`), and optional
  `quote` with the same shape. API docs:
  https://github.com/FxEmbed/FxEmbed/wiki/Status-Fetch-API. Send an identifying
  `User-Agent`, cache responses, and use no X credentials, no scraping, and no
  login cookies.

- SaucyBot's rules. Port the behavior, not the C#:

  1. Link pattern:
     `https?://(www\.|mobile\.)?(twitter|x|nitter)\.(com|net)/<user>/status/<id>`,
     ignoring optional `/video/N`, `/photo/N`, and `/<lang>` suffixes.
  2. Main tweet has a video or gif: reply with the text
     `https://fxtwitter.com/{screen_name}/status/{id}`. Discord renders the
     embed with playable video, text, and stats.
  3. Main tweet has only photos: build photo embeds (rule 5).
  4. Main tweet has no media but the quoted tweet does: a video or gif gives the
     link reply (rule 2); photos give photo embeds built from the quoted tweet's
     photos (rule 5).
  5. Photo embeds: one embed per photo. URL is the tweet URL. Color is
     `#1DA1F2`. Timestamp is `created_timestamp`. Author is
     `"{name} (@{screen_name})"` with the avatar as icon and a link to the
     author's profile. Description is the text from rule 7. Four inline fields:
     Replies, Retweets, Likes, Views. Image is the photo URL with `name=orig`.
     Footer text is "Twitter" with SaucyBot's Twitter icon URL from
     `Constants.cs`. Send at most 4 embeds per message, so 8 photos become 2
     reply messages.
  6. No media in either tweet: one embed of the same shape without an image.
  7. Text: linkify `@mentions` and `#hashtags` to `twitter.com` URLs, then
     escape Discord markdown. With a quoted tweet, append a blank line, then
     `> **Quoting {name} (@{handle})**`, then the quoted text with every line
     prefixed by `> `.
  8. If the composed description would exceed 4,096 characters, reply with the
     link from rule 2 instead of an embed. If one message's embeds exceed 6,000
     characters in total, use fewer embeds per message.
  9. If `possibly_sensitive` is true and the channel is not age-restricted (for
     a thread, check its parent), send nothing.
  10. Every reply is a thread reply to the original message with
      `allowedMentions` set to parse nothing, and it never pings the replied
      user.

- Reference tweets: `AnkanXplorer/status/2133528211921252795` (English video,
  link reply), `dilophosaurid/status/2133598420334223462` (text quoting a photo
  tweet, one photo embed with the Quoting block),
  `lau__almaraz/status/2133594531492929788` (`lang` `es`, video, translated
  embed).
- Jarvis today, in `/home/kevin/linux-config`: one Bun bridge with discord.js
  14.28.1 in `dot_local/share/jarvis/bridge.ts` (1,458 lines). The
  `messageCreate` handler (lines 1161-1235) ignores non-owner messages and
  every channel not listed in `access.channels` of
  `~/.config/jarvis/access.json`. Capabilities are defined by
  `ALL_CAPABILITIES` and `capabilitiesFor` (lines 83-122). Text leaves through
  `safeOutbound` and `sendOutbound` (lines 887-919), which apply
  `privacy-filter.py` and 1,900-character chunks. Nothing sends embeds or
  attachments. The 1214 low model path exists in
  `dot_local/share/jarvis/harnesses.json` as:
  `opencode run --standalone {prompt} -m opencode-go/deepseek-v4.1-flash#low --format json`,
  reached through `buildArgv` and `buildEnv` near lines 143-172.
- The two target channels, `443954787038265344` and `1555750085101494272`, are
  not in Jarvis config yet. Guild `1582831201968980202` is the Jarvis server,
  where you may create a test channel.

## Translation rule (new, beyond SaucyBot)

- Trigger when `tweet.lang` is present and is neither `en` nor `und`. Translate
  into English on the 1214 low path: a one-shot `opencode run` with
  `--archived`, no tools, and a prompt that holds only this instruction and the
  tweet text: "Translate this X post from {language} to English. Keep line
  breaks, @mentions, #hashtags, URLs and emojis unchanged. Output only the
  translation."
- Inside the embed, show the translated text in place of the original, under
  one italic first line "Translated from {Language}". Take the English language
  name from `Intl.DisplayNames`. Apply the same rule to the quoted text when
  `quote.lang` is also not English.
- A non-English video tweet cannot use the link reply, because Discord renders
  the unfurl text. Build the translated embed and attach to the same message
  the largest MP4 variant from the video object whose size, from a HEAD
  request, fits the upload limit for the guild's boost tier. Confirm the
  current tier table in Discord's docs before coding; SaucyBot assumes 10 MB.
  If no variant fits, reply with
  `https://fxtwitter.com/{screen_name}/status/{id}/en` and log
  `translation_fallback`.
- Fail open. On a translation timeout of 30 seconds, a privacy-filter block, or
  a model error, send the embed with the original text and log
  `translation_failed`. Run the translation text through `safeOutbound` before
  it enters an embed. Cache translations by tweet ID for the life of the
  process.
- Measure overhead on five non-English tweets. Record input tokens, output
  tokens, and wall time for each. Jarvis-added input should stay under 2,000
  tokens per call. If it cannot, report the floor you reached and what causes
  it.

## Work

1. Follow `AGENTS.md`. Record `git status --short` first.
   `data/usage-history.json` and `scripts/executable_volmix` are dirty from
   other work and stay untouched. Do not create a worktree. Read
   `docs/jarvis.md`, `dot_local/share/jarvis/contract.md`, and
   `docs/postmortem/2026-12-17-jarvis-dropped-discord-messages.md` before
   touching the bridge.
2. Create `plans/jarvis-tweet-unfurl.md` per `.agent/PLANS.md` and keep it
   current.
3. Evidence pass, read-only:
   - With REST, `GET /channels/{id}` for both target channels. If the bot is
     not in that guild or lacks Send Messages, Embed Links, or Attach Files,
     record it and continue in the test channel.
   - Pull the latest 100 messages from each target channel. Keep only messages
     whose author is a bot named SaucyBot. Save content, embeds, and timestamps
     under `/tmp/opencode/jarvis-tweet-unfurl/`.
   - Compare three of those messages against rules 2 to 10. If the live bot
     disagrees with the source on a rule, stop and report the difference before
     porting that rule.
   - Never commit the capture. Never print the bot token or `access.json`
     contents.
4. Implement in a new module, `dot_local/share/jarvis/tweet-unfurl.ts`, with
   `tweet-unfurl.test.ts`. Keep the hook in `bridge.ts` to a few lines, because
   that file is already over 1,000 lines:
   - pure functions for link matching, response classification, text
     composition, embed building, and message partitioning;
   - an FxTwitter client with a 15-second timeout, 3 attempts, an in-memory
     cache, an identifying `User-Agent`, and content-type validation;
   - the translator on the 1214 low path;
   - `tweet-unfurl` added to `ALL_CAPABILITIES`, with `capabilitiesFor`
     returning it only when a policy lists it, so it is opt-in;
   - in the `messageCreate` handler, before the owner check: for a non-owner,
     non-bot message in a channel with the `tweet-unfurl` capability, reply
     once per distinct tweet in message order, then return. For an owner
     message, run the unfurl only when the content is tweet links and
     whitespace and nothing else; any other owner message keeps today's agent
     turn.
   - In `~/.config/jarvis/access.json`, back the file up first, then add both
     target channels and a policy granting only `tweet-unfurl`.
5. Tests first. Watch each fail for the expected reason, then make it pass:
   - unit tests on versioned fixtures saved from the real API for the three
     reference tweets, plus built fixtures for 8 photos, 4 photos, text over
     4,096 characters, `PRIVATE_TWEET`, `NOT_FOUND`, `API_FAIL`, an HTML error
     body, `possibly_sensitive`, a gif, and a quote with photos;
   - end-to-end cases in the style of `bridge.e2e.test.ts` with `fakeClient`: a
     non-owner link message in an enabled channel, the same message in a
     channel without the capability, a bot-authored `fxtwitter.com` message
     (must not loop), and an owner prompt with a link plus other text (must
     still enqueue an agent turn and must not unfurl);
   - a translation case with a fake translator for success, timeout, and filter
     block.
6. Docs in the same change: `docs/jarvis.md` (behavior, setup, how to enable a
   channel, and that the `access.json` edit is machine-local),
   `dot_local/share/jarvis/contract.md` (new capability),
   `docs/jarvis-smoke-tests.md` (new rows), and known risks.
7. Verification, in this order:
   - `cd dot_local/share/jarvis && bun test`
   - `bash tests/scripts/executable_jarvis_test.sh`
   - `jarvis test opencode --plain`
   - `jarvis test claude --plain`

   Then create a `tweet-unfurl-test` channel in guild `1582831201968980202`,
   grant it `tweet-unfurl`, run `refresh-config`, and make `jarvis restart` the
   last action of that turn, because a restart drops in-flight turns. After the
   restart, post the three reference tweets and one 8-photo tweet in the test
   channel, and record the message IDs in the plan.
8. Commit and push per the `AGENTS.md` cadence, with docs and plan in the same
   commit.

## Constraints

- FxEmbed is the only tweet data source. No X API keys, no scraping, no
  logged-in cookies.
- Port from SaucyBot (MIT) with attribution in the module header. Do not copy
  code from the AGPL repos `kenhendricks00/FixEmbed` or `rx-twitter/rx-twitter`.
- Do not change the owner agent-turn path, `ChatQueue`, approvals, or
  reminders. The unfurl never enqueues an agent turn.
- Restart the bridge once, at the end.
- Ask before anything beyond this scope: new dependencies, other social sites,
  other channels, inviting bots.

## Done means

- All four verification commands pass, with output pasted in the plan.
- In the test channel: tweet 1 shows a link reply with playable video; tweet 2
  shows one photo embed with the Quoting block and four stat fields; tweet 3
  shows an embed with "Translated from Spanish", no Spanish text, and a
  playable video.
- The 8-photo tweet produced two reply messages of four embeds each.
- A channel without the capability and bot-authored messages produced no reply.
- Translation overhead numbers are in the plan.
- Final report: a `git diff --stat` table, the commit SHA, the push result,
  verification output, and open risks.
