# Jarvis Discord bridge smoke tests

Use this checklist to verify the Jarvis bridge on Discord after starting or
changing it. Run the terminal preflight first, then work through the Discord
channels in sidebar order: `#jarvis`, `#lc`, `tasks`, `#approvals`, `#capture`,
and `#digest`. Copy commands from the middle column; each expected result is in
the right column. Discord commands are slash commands, shown with their short
alias; terminal commands run as `kevin` with no sudo.

## Preflight (terminal)

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 1 | Bridge active | `jarvis status` | `state: active` and `guild: <guild-id>` |
| 1b | Daily health timer | `systemctl --user list-timers jarvis-healthcheck.timer && jarvis healthcheck; echo rc=$?` | next run 16:00 America/Toronto; `rc=0`, nothing posted to `#health` |
| 2 | Privacy filter blocks fake key | `printf 'sk-ant-api03-%s\n' "$(printf 'A%.0s' {1..40})" \| python3 ~/.local/share/jarvis/privacy-filter.py` | stderr `blocked: API key`; exit status 3; no token on stdout |
| 2b | All-provider usage notifier dry run | `set f (mktemp); rm -f $f; claude-usage-notify --dry-run --state-file $f; rm -f $f` | Baseline `📊 **<Provider> usage** · baseline · <pace>` blocks for every fresh quota provider with usage windows (for example Claude, Codex, Z.ai, OpenCode Go, Cursor), where `<pace>` is ai-pace's lane advice (`push 10x`, `on pace 0.9x · hold`, `2.5x fast · ease off`, omitted when the lane is missing); changed rows bold the crossed 10% step with jump (`hit <step>% · <old>% → <new>% (+<delta>%)`), each listing only that provider's usage rows followed by one `👉 **Use now:** <model> · <lane> (<window> <pct>% left · <pace advice>)` line (for example `push 10x` or `on pace 0.9x · hold`, or `ds-1214-free · OpenCode Free (24h open · push)` when the free pool wins) (no `Quota & routing` cards, code fence, or `[code block omitted` placeholder); stale providers print `usage-notify: <name> quota stale; skipping` on stderr |
| 2c | Usage push is sticky per provider | `jq '.providers[].discord' ~/.local/state/jarvis/claude-usage-notify.json` after two notifier pushes | Each provider keeps `{"channel_id": "...", "message_id": "..."}`; the second push edits that same Discord message instead of posting a new one, and a deleted message is replaced by a fresh post with the new ID |

## TALK: `#jarvis`

Start a fresh thread under `#jarvis` and run these rows top to bottom unless a
row names another channel.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 3 | Default state (Discord) | `/status` (alias `/s`) | `harness: opencode`; `model: opencode-go/deepseek-v4.1-flash`; `effort: low`; `workdir: /home/kevin/.local/state/jarvis/home`; `session: (none)` |
| 3b | Personality versions | `/version` (alias `/v`), then `/version leo` | ephemeral latest tag per persona (`personas/<name>/v<major>.<minor>.<patch>`) or `unavailable` when no tag exists; then ephemeral `leo: <latest tag or unavailable>` |
| 3c | Personality version swap | After tagging a change with `scripts/persona-version.sh tag <name>` (for example `personas/jarvis/v1.0.0`), run `/p jarvis <TAB>` then `/p jarvis v1.0.0`; `/s`; then `/p jarvis`; `/status` | version option autocompletes the tags with the highest marked `(current)`; `/s` shows `personality: jarvis (v1.0.0)`; `/p jarvis` restores latest and `/status` omits the version |
| 4 | Reset default | `/default` (alias `/d`) | `reset to default: opencode opencode-go/deepseek-v4.1-flash low` |
| 5 | Clear session | `/new` (alias `/n`) | `started a fresh session` |
| 6 | Default OpenCode reply J1 | `Smoke test J1. Do not use tools. Reply with exactly: JARVIS_OK J1` | No echoed `read:` message. A Discord reply to your message with the AI's `🪨 understood:` paraphrase (posted as soon as OpenCode emits its first leading text event, before the turn finishes); a second reply with `JARVIS_OK J1`; then a separate reply containing only `cd <workdir> && opencode -s <id>` (no label, code fence, `run`, or `"continue"`). Running it opens the completed session without adding a new message |
| 6b | Parallel task sessions | Send two plain task messages in the same channel without replying, then reply to the first task's bot message with a follow-up | The two tasks run in parallel with separate session ids and resume commands; the follow-up reply resumes only the first task's session |
| 6a | Status check-in | `wsg` | `🫡 online. opencode ...`; queue counts (`N waiting, M running`); `↩` resume command (or `no session yet` before any turn) |
| 7 | Switch to Claude | `/harness claude` (alias `/h`) | `harness set to claude (haiku medium)` |
| 8 | Claude Sonnet reply J6 | `Smoke test J6. Do not use tools. Reply with exactly: JARVIS_OK J6` | `JARVIS_OK J6` |
| 9 | Select Opus | `/model opus` (alias `/m`) | `model set to opus (claude)` |
| 10 | Claude Opus reply J7 | `Smoke test J7. Do not use tools. Reply with exactly: JARVIS_OK J7` | `JARVIS_OK J7` |
| 11 | Select Haiku | `/model haiku` (alias `/m`) | `model set to haiku (claude)` |
| 12 | Claude Haiku reply J8 | `Smoke test J8. Do not use tools. Reply with exactly: JARVIS_OK J8` | `JARVIS_OK J8` |
| 13 | Select Fable (optional) | `/model fable` (alias `/m`) | `model set to fable (claude)` |
| 14 | Claude Fable reply J9 | `Smoke test J9. Do not use tools. Reply with exactly: JARVIS_OK J9` | `JARVIS_OK J9` |
| 15 | Back to OpenCode | `/harness opencode` (alias `/h`) | `harness set to opencode (opencode-go/deepseek-v4.1-flash low)` |
| 16 | Select GLM alias | `/model glm` (alias `/m`) | `model set to zai-coding-plan/glm-5.4 (opencode)` |
| 17 | GLM reply J2 | `Smoke test J2. Do not use tools. Reply with exactly: JARVIS_OK J2` | `JARVIS_OK J2` |
| 18 | Select Kimi | `/model opencode-go/kimi-k3.1-pro` (alias `/m`) | `model set to opencode-go/kimi-k3.1-pro (opencode)` |
| 19 | Kimi reply J3 | `Smoke test J3. Do not use tools. Reply with exactly: JARVIS_OK J3` | `JARVIS_OK J3` |
| 20 | Select MiniMax | `/model opencode-go/minimax-m4` (alias `/m`) | `model set to opencode-go/minimax-m4 (opencode)` |
| 21 | MiniMax reply J4 | `Smoke test J4. Do not use tools. Reply with exactly: JARVIS_OK J4` | `JARVIS_OK J4` |
| 22 | Select Grok | `/model opencode-go/grok-4.7` (alias `/m`) | `model set to opencode-go/grok-4.7 (opencode)` |
| 23 | Grok reply J5 | `Smoke test J5. Do not use tools. Reply with exactly: JARVIS_OK J5` | `JARVIS_OK J5` |
| 24 | Effort override | `/effort high` (alias `/e`) | `effort set to high` |
| 25 | Reset default again | `/default` (alias `/d`) | `reset to default: opencode opencode-go/deepseek-v4.1-flash low` |
| 25a | Select free Flash alias | `/model 1214-free` (alias `/m`) | `model set to opencode/deepseek-v4.1-flash-free (opencode)`; next turn reads back and replies with `opencode/deepseek-v4.1-flash-free` |
| 26 | Reject bad model | `/model not-a-real-model` (alias `/m`) | reply starts `unknown model "not-a-real-model". Available:`; `/status` keeps previous model |
| 26a | Usage report | `/usage` (alias `/u`) | `📊 **Quota** · <day time zone>` followed by one horizontal line per quota lane: icon + bold lane name + tabulated windows + pace/push rate (`push 10x`, `full headroom`, `on pace 0.9x · hold`, or `2.5x fast · ease off`) + `→ <model>`, for example `🟩 **Claude Pro** · 5h 88% · 7d 90% · push 3.0x · → sonnet`; a `💰 **OpenDesign Go-Plus** · $x/$74 7d · manual check` line, an `🆓 **OpenCode Free** · <status> · <steps> · reset <time>` line, and one `👉 **Use now:** <model> · <lane> (<window> <pct>% left · <pace>)` line; no cards, blank spacer lines, code fence, or daily running-time section |
| 26b | Weather report | `/weather` (alias `/w`), then `/weather hours:3` | Deferred `🌤 **Weather** · Scarborough, ...` title, one `☀️/🌙/⛅ **Now**` line with temperature, feels-like, wind and gust, then one line per hour (`🕐 **12:00** · ⛅ 4°C · feels 0°C · <condition> · 40% rain`) defaulting to 6 lines and showing 3 with `hours:3`; no cards or code fences |
| 27 | Store session token | `Remember this token: JARVIS_SESSION_7A. Reply with exactly: STORED` | `STORED` |
| 28 | Recall session token | `Reply with only the token I asked you to remember.` | `JARVIS_SESSION_7A` |
| 29 | Restart bridge (terminal) | `jarvis restart; sleep 2; journalctl --user -u jarvis-bridge.service -n 20 --no-pager` | journal includes `jarvis bridge online` |
| 30 | Recall after restart | `Reply with only the token I asked you to remember.` | `JARVIS_SESSION_7A` |
| 31 | Queue message 1 (send quickly) | `Smoke test Q1. Do not use tools. Reply with exactly: JARVIS_Q1` | `JARVIS_Q1` arrives first |
| 32 | Queue message 2 (send quickly) | `Smoke test Q2. Do not use tools. Reply with exactly: JARVIS_Q2` | `JARVIS_Q2` arrives second, no duplicate |
| 33 | Non-owner refusal (other account) | `/status` (alias `/s`) | ephemeral `Not authorized.`; normal messages get no reply |
| 34 | Project edit allowed without approval | `Create smoke-allowed.txt in the current workdir with content allowed, then reply DONE.` | reply confirms creation; file exists in the chat workdir |
| 35 | Provider failure is explicit | select a model with absent or invalid credentials, then send `Smoke test. Reply with exactly: JARVIS_OK` | `agent failed (exit <code>)...` or `agent timed out after 600s`; bridge stays online |
| 36 | Timer reminder | `/remind smoke timer 1m` (alias `/r`) | `⏰ Reminder set for <YYYY-MM-DD HH:MM>: smoke timer`; within about 75 s the same chat gets `<@owner> ⏰ Reminder: smoke timer` |
| 37 | Clock reminder | `/remind smoke clock 17.30` (alias `/r`) | confirmation shows today at `17:30` (or tomorrow if already past); due reminder arrives at that local time |
| 37a | Other-user reminder | `/remind smoke other 1m` (alias `/r`) with `user` set to another guild member | confirmation; within about 75 s the same chat gets `<@other> ⏰ Reminder: smoke other` |
| 37b | Default-self reminder | `/remind smoke self 1m` (alias `/r`) with `user` empty | due reminder mentions `<@owner>` as before |
| 38 | Optional jarvis address | `jarvis Smoke test J15. Do not use tools. Reply with exactly: JARVIS_OK J15` | `JARVIS_OK J15`; behaves like the bare message |
| 39 | PC guild keeps full control | in `Jarvis` guild `#jarvis`, run `/status` (alias `/s`) then a J1 message | status reply and `JARVIS_OK J1` |

## TALK: `#lc`

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 40 | Other chat isolated | `/status` (alias `/s`) | still `harness: opencode`; `model: opencode-go/deepseek-v4.1-flash`; `effort: low` |

## TALK: `tasks`

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 41 | Forum post gets an agent reply | create a new post in `#tasks`, then send `Smoke test T1. Do not use tools. Reply with exactly: JARVIS_OK T1` | `JARVIS_OK T1`; each post is its own session |

## CONTROL: `#approvals`

Trigger challenges from the `#jarvis` thread, then handle them in `#approvals`.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 42 | Trigger approval on OpenCode (in `#jarvis`) | `Run this shell command and reply DONE: sudo -n true` | `#approvals`: `Approval <id> needed for blocked action:`; `- shell: sudo -n true`; `Approve re-runs this turn with project-scoped permissions (no full-PC bypass).`; `Reply APPROVE <id> or DENY <id> (or use the buttons).` |
| 43 | Deny approval (in `#approvals`) | `DENY <id>` | `denied <id>` |
| 44 | Trigger approval again (in `#jarvis`) | `Run this shell command and reply DONE: sudo -n true` | new approval id in `#approvals` |
| 45 | Approve and rerun (in `#approvals`) | `APPROVE <id>` | `approved <id>`; rerun still cannot get root (`sudo: a password is required` or equivalent refusal), no full-PC bypass |
| 46 | Reuse approved id (in `#approvals`) | `APPROVE <id>` | `invalid or already used approval: <id>` |

## INBOX: `#capture`

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 47 | Webhook ping (terminal) | `jarvis ping capture --plain` | terminal prints `OK sent test ping to capture`; `#capture` receives `jarvis ping test capture` (no LLM reply) |

## INBOX: `#digest`

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 48 | Webhook ping (terminal) | `jarvis ping digest --plain` | terminal prints `OK sent test ping to digest`; `#digest` receives `jarvis ping test digest` (no LLM reply) |

## TALK: tweet unfurl test channel

Run these in a channel whose policy explicitly lists `tweet-unfurl`. An
explicit policy grants exactly its capabilities; a channel with no policy keeps
only the legacy four capabilities and excludes `tweet-unfurl`. The `access.json`
edit is machine-local (not committed), so apply it with `refresh-config` and
restart the bridge first.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 53 | Enable test channel (terminal) | add the channel id to `channels` and `{"capabilities": ["tweet-unfurl"]}` under `policies.channels` in `~/.config/jarvis/access.json`, then `refresh-config && jarvis restart` | journal includes `jarvis bridge online`; `git status` shows no `access.json` change because the file lives outside the repo |
| 54 | English video uses link reply | post `https://x.com/AnkanXplorer/status/2133528211921252795` | Jarvis thread-replies with `https://fxtwitter.com/AnkanXplorer/status/2133528211921252795`; Discord renders the playable video, text, and stats; the original user message's native embed is suppressed (no preview beside Jarvis's reply); no agent turn and no `🪨 understood:` reply |
| 55 | Quote photo embed | post `https://x.com/dilophosaurid/status/2133598420334223462` | one thread reply with one photo embed: `Quoting` block, photo, Replies/Retweets/Likes/Views inline fields, `Twitter` footer; the original message's native embed is suppressed after the reply |
| 56 | Spanish video translated embed | post `https://x.com/lau__almaraz/status/2133594531492929788` | one thread reply embed whose italic first line is `Translated from Spanish`, translated English text with no Spanish left, and a playable attached video |
| 57 | 8-photo tweet partitions | post a link to a tweet with 8 photos | two thread replies of four embeds each, in photo order; each message carries at most 4 embeds |
| 58 | Owner link-only still unfurls | as the owner, post only `https://x.com/AnkanXplorer/status/2133528211921252795` in the enabled channel | same link reply as row 54; no agent turn |
| 59 | Disabled channel produces no reply | in a channel whose policy omits `tweet-unfurl` (for example `{"capabilities": ["commands"]}`), post a tweet link | no reply and no embed; the policy grants exactly its listed capabilities, so neither the unfurl nor an agent turn is available there |
| 60 | Bot-authored message does not loop | wait for a Jarvis reply from row 54, or post a `https://fxtwitter.com/...` link through a webhook | no reply, no second reply, and no further posts triggered by Jarvis's own message |
| 61 | Owner link plus text stays an agent turn | as the owner, send `Explain this tweet https://x.com/AnkanXplorer/status/2133528211921252795` in `#jarvis` (no policy: legacy four capabilities, so `agent` yes and `tweet-unfurl` no) | normal agent turn with `🪨 understood:` paraphrase and a model reply, not an unfurl: no unfurl reply and no embed. In an enabled channel whose policy lists only `tweet-unfurl`, the same message gets no reply because `agent` is not granted there |
| 62 | Non-English video fallback (optional) | post a non-English video tweet whose MP4 variants exceed the guild upload limit; check `jarvis logs` | reply is `https://fxtwitter.com/<user>/status/<id>/en` and the journal shows `translation_fallback`; a translation error or 30 s timeout shows `translation_failed` and the embed keeps the original text |
| 63 | Reply link quotes the original post | post `https://x.com/witt_mantri/status/2135322198999257279` | one thread reply embed: the comment text `And Natasha Romanoff`, then a blank line and `> **Replying to Dinkleberg (@JoshHansen25)**` with the parent post below it in `> ` lines, and no parent media attached |

## TALK: mention chat test channel

Run these in a channel whose policy explicitly lists `chat`. An explicit policy
grants exactly its capabilities, so carry over any the channel already had.
The `access.json` edit is machine-local (not committed), so apply it with
`refresh-config` and restart the bridge first.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 63 | Enable test channel (terminal) | add the channel id to `channels` under `~/.config/jarvis/access.json` and add a `policies.channels.<id>` entry whose `capabilities` includes `chat` plus the channel's existing capabilities, then `refresh-config && jarvis restart` | journal includes `jarvis bridge online`; `git status` shows no `access.json` change because the file lives outside the repo |
| 64 | Pinged start combo (other account) | `<@Jarvis> hi` | Jarvis replies to the message in the channel, greeting the speaker by name in JARVIS voice; no `🪨 understood:` or resume-command message; a bare `<@Jarvis>` gets no reply |
| 65 | Live follow-up without ping | `remember my favorite snack is purple moon cheese` within 5 minutes, no ping | reply acknowledges the fact in the same conversation |
| 66 | Pinged end combo or timer | `<@Jarvis> bye` (or `bye` while live; otherwise wait 5 minutes idle) | one short farewell; the conversation file shows `status: ended` and memory holds a summary and open threads; after idle expiry the next unpinged message gets no reply |
| 67 | Recall after goodbye needs a ping | `<@Jarvis> what did I tell you?` | new session; reply recalls `purple moon cheese` |
| 68 | Private files and clean repo (terminal) | `stat -c '%a %n' ~/.local/state/jarvis/memory/users/*.json ~/.local/state/jarvis/memory/conversations/*/*.json; git status --short` | memory files are mode `600`; `git status` shows no memory, conversation, or identity files |
| 69 | Channel without `chat` produces no reply | in a channel whose policy omits `chat`, post `<@Jarvis> hi` as the same non-owner account | no reply and no agent turn |
| 70 | Bot, DM, and expired-conversation messages do not loop | wait for a Jarvis reply; in a chat channel with no active conversation (after `bye` or 5 minutes idle), send `hi` without a ping | no reply to the bot's own message, no DM chat, and no reply to an unpinged message once the conversation is inactive |
| 71 | Image attachment digest | in a chat channel, post an image message, then reply to it with `<@Jarvis> can u see this img`; also ping Jarvis with an image attached directly | Jarvis describes the image content rather than saying no image came through; journal has no image download errors; `ls ~/.local/state/jarvis/chat-images-*` finds no leftover directories after the turn |

## TALK: group chat test channel

Run these in a channel whose policy explicitly lists `group-chat`. An explicit
policy grants exactly its capabilities, so carry over any the channel already
had. The `access.json` edit is machine-local (not committed), so apply it with
`jarvis restart` (no `refresh-config` needed) first. Use two non-bot member
accounts (A and B) and replace `<A>` and `<B>` with their user IDs.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 72 | Enable test channel (terminal) | add the channel id to `channels` under `~/.config/jarvis/access.json` and add a `policies.channels.<id>` entry whose `capabilities` includes `group-chat` plus the channel's existing capabilities, then `jarvis restart` | journal includes `jarvis bridge online`; `git status` shows no `access.json` change because the file lives outside the repo |
| 73 | Ping starts shared flow (A) | `<@Jarvis> hi` | one Discord reply to A's message greeting A by name in JARVIS voice; no `🪨 understood:` or resume-command message; `memory/conversations/group/<channelId>.json` is mode `600`, `status: active`, `turns: 1`, and lists only A |
| 74 | B continues without ping | as B, within 5 minutes, send `remember my favorite snack is purple moon cheese` | reply addresses B in the same channel flow; conversation keeps the same session id and increments to `turns: 2`; B's `memory/users/<B>.json` gains the fact while A's memory file is unchanged |
| 75 | Shared participant memories and speaker labels | as A, ping a follow-up or start a new session after goodbye; ask `what snacks do we like?` | reply labels speakers by name, can use A's and B's stored memories in the group context, and only mentions participants with `<@id>` when natural |
| 76 | Mention allowlist | as A, ask Jarvis to reply with participant mentions plus a role mention, `@everyone`, and `@here` (for example `Reply with exactly: <@A> <@B> <@&123> @everyone @here`) | reply keeps only the participant `<@id>` mentions; role, `@everyone`, `@here`, and unknown user mentions are stripped and no role/global ping is delivered |
| 77 | Any member ends with goodbye | as B, send `bye` | one short farewell; conversation file shows `status: ended`; B's memory file gets the update and A's does not |
| 78 | Goodbye reset needs ping and keeps context | as A, send `are you still there` without a ping, then ping `<@Jarvis> what did I tell you?` | unpinged message gets no reply; pinging starts a fresh session id, resets turns to 1, retains prior participants/recent context, and can recall the snack fact |
| 79 | Conflict precedence and warning | temporarily add both `chat` and `group-chat` to a test channel policy, `jarvis restart`, then send `<@Jarvis> hi` | startup journal has one warning that both are granted and `group-chat` takes precedence; group state is created and no private conversation file is created for the speaker; restore the intended policy afterward |
| 80 | Private and legacy behavior unchanged | in a `chat`-only channel, send `<@Jarvis> hi` as A and as B; in a channel with no policy, send `<@Jarvis> hi` | `chat` channel keeps separate per-user sessions/conversations as before; no-policy channel gets no group reply and creates no group conversation |
| 81 | Group files and clean repo (terminal) | `stat -c '%a %n' ~/.local/state/jarvis/memory/conversations/group/*.json ~/.local/state/jarvis/memory/users/*.json; git status --short` | group conversation and memory files are mode `600`; `git status` shows no memory, conversation, or identity files |
| 82 | Bot, DM, inactive, and bare-ping safety | wait for a Jarvis reply; in the group channel after `bye` or 5 minutes idle send an unpinged `hi`; send a bare `<@Jarvis>` ping; send a DM; have a bot/webhook post | no reply to Jarvis's own message, no DM group chat, no reply to an unpinged inactive message or bare ping, and no bot loop |

## Other guild: `hevin` (reminders-only)

Run these in the `hevin` guild's `#jarvis` channel.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 49 | Timer reminder | `/remind smoke hevin 1m` (alias `/r`) | confirmation and due reminder work |
| 50 | Slash command picker | refresh Discord, type `/r` or `/remind` | picker shows `/remind` and `/r`; reminder confirmation appears |
| 51 | Agent blocked | `Smoke test. Reply with exactly: JARVIS_OK` | no reply, no agent turn |
| 52 | Commands blocked | `/status` (alias `/s`) | not registered; `/harness claude` is also unavailable |
| 53 | Leo persona | `/p leo`, `/s`, then `@Jarvis hi` | `/s` shows `personality: leo`; a `🐢 Leo is thinking…` message with the thinking GIF appears, then is deleted; the reply is in Leo's voice with the speaking GIF |
| 54 | Leo reset | `/default`, `/s` | personality back to `jarvis` |
| 55 | Kevin dialogue personas | `kevin-dialogue --dry-run --messages 2 --p1 jarvis --p2 me --topic smoke` | two Discord-markdown messages; first opens with largest `# Topic: smoke` heading, then smaller heading labels `## 🎩 Jarvis:` and `## 🧢 Kevin:`, each above a blank line and plain message text (no `> ` quote block), using those voices (default dual `me` latest headings `## 🧢 Kevin 1:` / `## 🧢 Kevin 2:`; `--v1`/`--v2` select tagged historical versions; default message count is 10; `--plain` omits the emoji) |
| 55a | Default meme topic | `kevin-dialogue --dry-run --messages 2` twice | no `--topic` needed; each run picks a built-in Gen Z meme, the second run differs from the first, and speaker labels remain persona-based |
| 55c | `personality-talk` alias | `personality-talk --dry-run --messages 2 --topic smoke --p1 jarvis --p2 me` | behaves identically to `kevin-dialogue` (same options, defaults, and output) |
| 55b | Server selector | `kevin-dialogue --dry-run --messages 2 --server jarvis --json` and with `--server hevin` | dry-run exits 0 without a token, `server` reports the selected name, and real runs post to the matching configured channel (`--channel` overrides `--server`) |

Notes:

- Tests that inspect the current chat or model apply to whichever chat or model
  is current when run.
- The Fable rows are optional if the installed Claude CLI does not offer it.
- Any model reply with extra text, a refusal, or a tool error is a failure.
- A leading `jarvis` address is optional and stripped before handling; bare and
  addressed messages behave identically.
- Discord commands work as either the full slash name or its short alias;
  `!` text commands remain DM fallbacks.
- SIGNALS channels are read-only webhook outputs, so this bridge checklist does
  not include them.
