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
| 2b | All-provider usage notifier dry run | `set f (mktemp); rm -f $f; claude-usage-notify --dry-run --state-file $f; rm -f $f` | Baseline `📊 **<Provider> usage** · baseline` blocks for every fresh quota provider with usage windows (for example Claude, Codex, Z.ai, OpenCode Go, Cursor); stale providers print `usage-notify: <name> quota stale; skipping` on stderr |

## TALK: `#jarvis`

Start a fresh thread under `#jarvis` and run these rows top to bottom unless a
row names another channel.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 3 | Default state (Discord) | `/status` (alias `/s`) | `harness: opencode`; `model: opencode-go/deepseek-v4.1-flash`; `effort: low`; `workdir: /home/kevin/.local/state/jarvis/home`; `session: (none)` |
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

## Other guild: `hevin` (reminders-only)

Run these in the `hevin` guild's `#jarvis` channel.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 49 | Timer reminder | `/remind smoke hevin 1m` (alias `/r`) | confirmation and due reminder work |
| 50 | Slash command picker | refresh Discord, type `/r` or `/remind` | picker shows `/remind` and `/r`; reminder confirmation appears |
| 51 | Agent blocked | `Smoke test. Reply with exactly: JARVIS_OK` | no reply, no agent turn |
| 52 | Commands blocked | `/status` (alias `/s`) | not registered; `/harness claude` is also unavailable |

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
