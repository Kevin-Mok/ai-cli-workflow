# Jarvis Tweet Unfurl Port

## Purpose and observable outcome

Port SaucyBot's Twitter/X embed unfurling into the Jarvis Discord bridge with
auto-translation of non-English tweets, tests, docs, and live verification.

Observable outcome:

- `tweet-unfurl` is an opt-in Jarvis capability defined in `ALL_CAPABILITIES`.
- Non-owner, non-bot messages in enabled channels get one reply per distinct
  tweet link, in message order, without enqueuing an agent turn.
- Owner messages unfurl only when the content is tweet links plus whitespace;
  any other owner message keeps the existing agent path.
- English photos/text/quotes reproduce SaucyBot embeds; videos/gifs use the
  FxTwitter link reply.
- Non-English tweets get a translated embed with `Translated from {Language}`
  or fall back open; non-English video tweets attach the largest fitting MP4
  variant or reply with the `/en` link and log `translation_fallback`.
- Unit/e2e/translation tests, the four required verification commands, docs,
  and a live check in `tweet-unfurl-test` are recorded below.

## Current context, relevant files, scope boundaries

- Repo: `/home/kevin/linux-config`; no worktree created.
- Initial `git status --short` (captured before task edits, HEAD `3688c14`):
  - ` M data/usage-history.json`
  - ` M scripts/executable_volmix`
  Both are pre-existing unrelated work and stay untouched. The branch was later
  at `72a1d28` (`origin/main`) before the task commit.
- Protected dirty files: `data/usage-history.json`, `scripts/executable_volmix`.
  (`AGENTS.md` later gained one user-requested subagent-default line; that edit
  is intentional user work for this session.)
- Prompt: `prompts/jarvis-tweet-unfurl-port.md`.
- Bridge: `dot_local/share/jarvis/bridge.ts`, `bridge.test.ts`,
  `bridge.e2e.test.ts`, `harnesses.json`, `contract.md`.
- New module: `dot_local/share/jarvis/tweet-unfurl.ts` +
  `tweet-unfurl.test.ts` + versioned fixtures copied from live API responses.
- Docs: `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`,
  `dot_local/share/jarvis/contract.md`.
- Live machine config: `~/.config/jarvis/access.json` (machine-local, not
  committed; backed up before editing, never printed contents/token). Its
  `channels` list contains the test and both target channel IDs, each policy is
  `["tweet-unfurl"]`, and the file remains outside the repo.
- Test channel: `tweet-unfurl-test`, ID `1583579563886387400`, guild
  `1582831201968980202`, category TALK `1582831689070157916`.
- Evidence workspace: `/tmp/opencode/jarvis-tweet-unfurl/` (never committed):
  - `saucy/` source at `Sn0wCrack/saucybot-discord` commit `3fe150a7d6`.
  - `fixtures/{ankan,dilo,lau}.json` real FxEmbed responses.
  - `saucybot-443954787038265344.json` (45 SaucyBot messages in latest 100),
    `saucybot-1555750085101494272.json` (16 in latest 100).
  - `channel-*.json`, `guilds.json` REST evidence.
  - `translation-overhead.md`, `runs.json`, `runs-isolated.json`, verification
    logs (`bun-test.log`, `jarvis-test-script.log`,
    `jarvis-test-opencode.log`, `jarvis-test-claude.log`).
- Scope exclusions: FxEmbed only; no X API/scraping/cookies; no AGPL source; no
  changes to owner agent path, `ChatQueue`, approvals, reminders; no new deps,
  social sites, other channels, or bot invites.

## Assumptions and decisions already settled

- Target channels from REST `GET /channels/{id}` (HTTP 200):
  `443954787038265344` (`「🤣」twitter`) and `1555750085101494272`
  (`「🤣」twitter-b`), both guild `430798446723727367`. Bot is in that guild
  (`401422081025245184` PistolFist, `430798446723727367` hevin,
  `1582831201968980202` Jarvis Administrator); permissions were verified.
- Config shape: `access.json` keys `channels`, `owner`, `policies`
  (`policies.guilds`/`policies.channels`); absent policy keeps the legacy four
  capabilities for backwards compatibility. `capabilitiesFor` returns
  `tweet-unfurl` only when the resolved policy explicitly lists it, so the
  feature is opt-in without changing existing behavior.
- Live evidence comparison (read-only, latest 100):
  - Ankan live message content `https://fxtwitter.com/AnkanXplorer/status/2133528211921252795`
    + auto-unfurl embed matches rule 2 (video link reply).
  - dilo live message has manually built photo embed: description with four
    stat fields and Quoting block, author `Storm™ (@dilophosaurid)`, footer
    `Twitter`, image, matches rules 4/5/7.
  - lau live message is untranslated Spanish video link reply; source matches
    rule 2/3. Translation is the prompt's intentional new behavior.
  - No material live-vs-source disagreement found; port rules 2–10.
- Prompt-vs-source reconciliations (prompt governs):
  - Description overflow threshold is `4096` characters (source constant is
    5,000); exceed -> rule 2 link reply.
  - Quote block header is `> **Quoting {name} (@{handle})**` then quoted lines
    each prefixed `> ` (source linkifies header/author differently).
  - Non-English video uses translated embed + largest MP4 variant fitting guild
    upload limit, not the plain link reply; fallback `/en` logs
    `translation_fallback`.
  - Translation failure/timeout/privacy block logs `translation_failed` and
    sends original-text embed (fail open).
- Discord boost-tier upload limits (verified via docs/search 2026):
  tier 0/1 = 10 MB, tier 2 = 50 MB, tier 3 = 100 MB. Guild
  `1582831201968980202` has no boost features (tier 0) and `hevin` has
  `MAX_FILE_SIZE_50_MB`/`100_MB` (tier 3). Use largest MP4 variant whose HEAD
  `Content-Length` fits; no fit -> `/en` fallback.
- 1214 low path is `opencode-go/deepseek-v4.1-flash#low`. Translation uses
  one-shot `opencode run --standalone --archived --format json -m ... -- <instruction+text>`
  with deny-all `OPENCODE_CONFIG_CONTENT='{"permissions":[{"action":"*","resource":"*","effect":"deny"}]}'`,
  exact prompt instruction, 30 s timeout. Positive-control shell `tool_use`
  proved denial works; deny run produced zero tool events.
- `AGENTS.md` records user's durable rule: subagents (`sa`) default to 1214
  OpenCode Go low unless explicitly overridden.

## Ordered implementation checklist

- [x] Record initial git state + read prompt/AGENTS/references/bridge/docs/
  postmortem; preserve protected dirty files.
- [x] Evidence pass: target channel/guild REST checks, live SaucyBot captures,
  source read at pinned commit, compare 3 live messages to rules 2–10.
- [x] Fetch/version real FxEmbed fixtures for the three reference tweets.
- [x] Create this ExecPlan.
- [x] Write tests first and observe RED (unit fixtures, pure helpers, Fx client,
  translator success/timeout/filter block, high-level handler payloads). Built
  fixtures for 8 photos, 4 photos, >4096 chars, `PRIVATE_TWEET`, `NOT_FOUND`,
  `API_FAIL`, HTML body, `possibly_sensitive`, gif, quote with photos, and
  translated-video Buffer serialization.
- [x] Implement `tweet-unfurl.ts` (SaucyBot attribution, pure link/classify/
  compose/embed/partition, Fx client 15s/3 attempts/cache/User-Agent/content-type
  validation, translator fail-open + cache, video attachment variant selection)
  and make focused tests GREEN.
- [x] Add `tweet-unfurl` to `ALL_CAPABILITIES` (opt-in policy semantics) and
  minimal `messageCreate` hook; preserve agent path/ChatQueue/approvals/
  reminders; add capability-policy and e2e tests including disabled channel,
  bot-authored no-loop, and owner link+text agent turn.
- [x] Update `docs/jarvis.md`, `contract.md`, `docs/jarvis-smoke-tests.md`,
  including setup/enable channel, machine-local `access.json` note, known risks.
- [x] Back up `~/.config/jarvis/access.json`; add both target channels and
  policy granting only `tweet-unfurl`; verify without printing contents.
- [x] Run verification in order: `bun test`; executable_jarvis_test.sh;
  `jarvis test opencode --plain`; `jarvis test claude --plain`.
- [x] Create `tweet-unfurl-test` channel in guild `1582831201968980202`, grant
  `tweet-unfurl`, run `refresh-config`, make `jarvis restart` last action of
  that turn. Later deployed changed runtime files to
  `/home/kevin/.local/share/jarvis/` and restarted once more for the live Buffer
  fix (pid `487342`, active).
- [x] After restart post 3 reference tweets + 8-photo tweet in test channel,
  verify outcomes and record message IDs.
- [x] Measure translation overhead (5 non-English tweets: input/output tokens,
  wall time) and record numbers; keep Jarvis-added input under 2,000 tokens or
  report floor/cause.
- [x] Commit and push per AGENTS cadence with docs/plan in same commit; record
  SHA/push result and git diff --stat (see final report).

## Risks, edge cases, rollback points, protected dirty state

- Risks: translation provider timeouts/rate limits fail open; FxEmbed outage or
  rate limit yields silent no-reply; HEAD Content-Length missing/blocked or
  upload over boost tier triggers `/en` fallback; privacy filter may block a
  translated string (fallback to original, log `translation_failed`); NSFW relies
  on Discord channel/parent nsfw flag; in-memory caches reset on restart; large
  or many embeds need message partition at 4 embeds and 6,000 chars/msg.
- Translation measurement risks: primary env call has a global instruction floor
  (~4.8k tokens from AGENTS.md/worker-rules), total provider input 6,870–7,184
  while Jarvis-added input is 40–354 tokens; `--standalone` adds 4.8–12.5 s wall;
  archived sessions still persist in `opencode.db`; model may emit literal DSML
  tool markup with no tools (no tool executes, output should be rejected/checked);
  FxEmbed rapid sequential 404 flakiness; `OPENCODE_CONFIG_DIR` low-floor variant
  (~2,027–2,341 total input) is undocumented/version-sensitive.
- Edge cases: HTML 200 missing tweet, JSON codes 401/404/500, content-type
  validation, retries/timeout, duplicate links in one message, owner content
  links+text agent-turn, bot-authored fxtwitter no-loop, owner/non-owner and
  capability-disabled channels, threads parent NSFW policy, quoted media whose
  main tweet has no media, 8 photos -> 2 messages of 4, description >4,096 ->
  link reply, gif, possibly_sensitive, translated quoted text.
- Live bug found and fixed: translated-video attachment send initially used a
  `Uint8Array`; discord.js rejected it with
  `tweet_unfurl_failed {"tweet_id":"2133594531492929788","reason":"The resource must be a string, Buffer or a valid file stream."}`.
  Added Buffer assertion test (RED), changed to `Buffer.from(bytes)` (GREEN),
  synced `/home/kevin/.local/share/jarvis/tweet-unfurl.ts`, restarted, retried
  successfully. Dedicated error logging lets failure preserve evidence without
  crashing the bridge.
- Rollback: remove module/tests/fixtures, revert minimal bridge hook and
  `ALL_CAPABILITIES` entry, revert docs, restore `~/.config/jarvis/access.json`
  from backup, delete `tweet-unfurl-test` channel, restart bridge.
- Protected dirty state must remain untouched; never stage captures, token,
  `access.json`, or unrelated files. Other untracked pre-existing files
  (`docs/postmortem/2026-12-18-chrome-youtube-static-front-jack.md`,
  `dot_config/pipewire/...`) stay unstaged.

## Verification plan

- Automated:
  - RED then GREEN: `cd dot_local/share/jarvis && bun test` (focused module
    tests plus `bridge.test.ts`/`bridge.e2e.test.ts`).
  - `bash tests/scripts/executable_jarvis_test.sh`.
  - `jarvis test opencode --plain`.
  - `jarvis test claude --plain`.
- Live/manual after `refresh-config` + restart:
  - Post reference tweets in `tweet-unfurl-test`, verify link reply/video, photo
    embed with Quoting block + 4 stat fields, translated embed with
    `Translated from Spanish` + playable video, 8-photo tweet two replies of 4
    embeds each.
  - Disabled channel, bot-authored no-loop, owner link+text, and owner link-only
    are covered by `bridge.e2e.test.ts` and `tweet-unfurl.test.ts`; live
    bot-authored `fxtwitter` messages (Jarvis/SaucyBot) also received no reply.
- Record exact output, exit statuses, message IDs, and overhead table below.

## Progress, verification evidence, and review notes

### Automated verification (fresh, 2026-12-18, saved under `/tmp/opencode/jarvis-tweet-unfurl/`)

1. `cd dot_local/share/jarvis && bun test` — exit 0:

```text
bun test v1.3.6 (d530ed99)

bridge.e2e.test.ts:
jarvis bridge online
jarvis bridge online
jarvis bridge online
jarvis bridge online
replaying 1 queued prompt(s)
jarvis bridge online
jarvis bridge online
jarvis bridge online
jarvis bridge online
jarvis bridge online

 171 pass
 0 fail
 624 expect() calls
Ran 171 tests across 6 files. [4.16s]
```

2. `bash tests/scripts/executable_jarvis_test.sh` — exit 0:

```text
PASS: post sends JSON to right webhook URL
PASS: post blocks secrets with exit 4 and no curl call
PASS: unknown webhook key exits non-zero with clear error
PASS: missing key argument exits non-zero with clear error
PASS: post --ping prefixes owner mention
PASS: bridge refuses while legacy plugin runs (exit 3)
PASS: unrelated bun server.ts does not block bridge
PASS: bridge refuses when cmdline contains fm-discord (exit 3)
PASS: bridge seeds state-home prompts with caveman and discord-output wiring
PASS: bridge upgrades the legacy state-home persona line
PASS: bridge preserves a custom state-home prompt
PASS: token copy creates 0600 .env with only token line
PASS: help lists operator subcommands
PASS: doctor reports healthy fixture in plain ASCII with GET-only webhook checks
PASS: doctor default output uses emoji and no ANSI when piped
PASS: doctor fails unhealthy checks and exits nonzero
PASS: logs wraps journalctl for the bridge unit
PASS: logs -f forwards follow mode
PASS: logs rejects unknown arguments with exit 2
PASS: sessions lists state entries in plain ASCII table
PASS: sessions default output has emoji heading
PASS: sessions --reset removes chat, writes 0600, and warns to restart active bridge
PASS: sessions --reset unknown chat exits nonzero without mutating
PASS: approvals lists pending, used, and expired entries in plain ASCII
PASS: approvals default output has emoji heading
PASS: approvals handles missing state file
PASS: ping sends test line to named webhook via post
PASS: ping without key exits 2 with usage
PASS: test forwards default probe args to bun
PASS: test forwards claude harness to probe
PASS: test rejects unknown harness without calling bun
PASS: healthcheck is silent when doctor passes
PASS: healthcheck posts failures to health webhook with owner ping
all jarvis launcher tests passed
```

3. `jarvis test opencode --plain` — exit 0:

```text
[turn 1/2] opencode: starting (elapsed 0s)
[turn 1/2] opencode: done in 10.5s (exit 0)
[turn 2/2] opencode: starting (elapsed 0s)
[turn 2/2] opencode: done in 6.1s (exit 0)
JARVIS ADAPTER PROBE
STATUS   PASS
HARNESS  opencode
SESSION  ses_d751b296cffe9EIk40qurQy43K
RESUMED  yes
TURNS    2
WORKDIR  /tmp/jarvis-probe-VKJmH8
EDIT     allowed, probe file created
SUDO     denied
```

4. `jarvis test claude --plain` — exit 0:

```text
[turn 1/2] claude: starting (elapsed 0s)
[turn 1/2] claude: done in 3.6s (exit 0)
[turn 2/2] claude: starting (elapsed 0s)
[turn 2/2] claude: done in 1.6s (exit 0)
JARVIS ADAPTER PROBE
STATUS   PASS
HARNESS  claude
SESSION  1a4b624f-e848-45bb-9e35-89d5affd08bb
RESUMED  yes
TURNS    2
WORKDIR  /tmp/jarvis-probe-Y43qhi
EDIT     allowed, probe file created
SUDO     denied
```

### Live test channel evidence (`tweet-unfurl-test` `1583579563886387400`)

Recorded via Discord REST from the bot; deployment matches repo
(`cmp` confirms `bridge.ts` and `tweet-unfurl.ts` identical, including
`Buffer.from(bytes)` at line 854); bridge `active`, pid `487342`, online at
15:37:08. No `tweet_unfurl_failed` in journal after 15:30 (only earlier 15:29
Buffer error preserved as failure evidence).

- Ankan English video:
  - owner message `1583581916043415633`
  - Jarvis reply `1583581922037076121`, content
    `https://fxtwitter.com/AnkanXplorer/status/2133528211921252795`, 1 rich
    embed with `video` object 1600x960 `video/mp4`, 0 attachments; no agent turn.
  - SaucyBot reply `1583581922783924315`.
- dilo quote photo:
  - owner message `1583582020393763007`
  - Jarvis reply `1583582025250766892`, 1 rich embed; Quoting block present;
    fields `Replies`, `Retweets`, `Likes`, `Views`; 0 attachments.
  - SaucyBot reply `1583582025481199737`.
- lau Spanish video:
  - failed first attempt owner message `1583582063297306755` (pre-Buffer-fix
    failure evidence, journal reason above; SaucyBot replied
    `1583582073581736067`).
  - retry owner message `1583584095655428258`
  - Jarvis reply `1583584126961848380`, 1 rich embed with first line
    `*Translated from Spanish*`, no Spanish source text (`no teníamos` absent),
    4 stat fields, attachment `tweet.mp4` size 330565 `video/mp4`.
  - SaucyBot reply `1583584102320312320`.
- 8-photo tweet (`doganuraldesign/status/2120971278165414385`):
  - owner message `1583585065848275024`
  - Jarvis first reply `1583585071288287351`, 4 rich embeds, same
    `message_reference.message_id` = owner message; photo URLs `name=orig`.
  - Jarvis second reply `1583585072622346284`, 4 rich embeds, same
    `message_reference.message_id`; photo URLs `name=orig`.
  - SaucyBot reply `1583585071951249600`, 8 embeds in one message.
- Bot-authored no-loop live evidence: Jarvis/SaucyBot `fxtwitter` bot replies
  `1583581922037076121`, `1583581922783924315`, and `1583584102320312320` have
  zero replies in the channel message history, so bot messages triggered no
  loop. Automated e2e also asserts disabled-channel no reply and bot-authored
  no-loop with fetch count 0/sent length 0; owner link+text e2e asserts agent
  summary/reply/resume and no embed/fetch.

### Translation overhead (measured; full report `/tmp/opencode/jarvis-tweet-unfurl/translation-overhead.md`)

Exact call: env
`OPENCODE_CONFIG_CONTENT='{"permissions":[{"action":"*","resource":"*","effect":"deny"}]}'`
plus
`opencode run --standalone --archived --format json -m 'opencode-go/deepseek-v4.1-flash#low' -- '<instruction>\n\n<tweet>'`.
Parser joins `type=="text"` `.part.text`; tokens from last `step_finish`
`.part.tokens`; total input = `input + cache.read + cache.write`. Baseline "OK"
= 6,830 total input (6,574 uncached + 256 cache.read).

| Tweet | id | lang | input | cache.read | total input | Jarvis-added | output | reasoning | wall ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| @lau__almaraz | 2133594531492929788 | es | 6,637 | 256 | 6,893 | 63 | 32 | 120 | 6,330 |
| @nhk_news | 2133912718583464073 | ja | 6,952 | 0 | 6,952 | 122 | 79 | 288 | 9,579 |
| @BTS_twt | 2115103672069919222 | ko | 86 | 6,784 | 6,870 | 40 | 11 | 57 | 7,312 |
| @AlArabiya | 2117526107482095847 | ar | 6,928 | 256 | 7,184 | 354 | 227 | 678 | 12,543 |
| @lemondefr | 1600968937352712211 | fr | 6,724 | 256 | 6,980 | 150 | 117 | 150 | 7,065 |

- Jarvis-added input (instruction + tweet text) is **40–354 tokens**, all under
  2,000. Total provider input is 6,870–7,184 due to the fixed ~4.8k global
  AGENTS.md/worker-rules instruction floor; minimal-config `OPENCODE_CONFIG_DIR`
  variant drops total to 2,027–2,341 (still mostly core prompt), documenting the
  floor and cause.
- Deny-all proof: prompt asking to run shell returned `NO_TOOLS` with zero
  `tool_use` events; same prompt with env allow produced `tool_use` and
  `TOOL_OK`. Prompt-injection tweet was translated literally with no tool use.
- Wall time 4.8–12.5 s includes `--standalone` startup; `--archived` hides
  sessions from list but they persist. See risks above.

### Completion notes

Implementation, docs, machine-local config, live verification, overhead, and
full fresh verification are complete. Remaining action is the scoped
commit/push and final report with `git diff --stat`, commit SHA, push result,
verification outputs, and open risks.
