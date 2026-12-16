# Jarvis Discord bridge smoke tests

Start a fresh thread under `#jarvis`. Run rows in order, top to bottom. Each
command is one line to copy and paste. `!` commands are Discord messages;
terminal commands run as `kevin` with no sudo.

| # | Test | Copy-paste command | Expected output |
|---|---|---|---|
| 1 | Bridge active (terminal) | `jarvis status` | `state: active` and `guild: <guild-id>` |
| 2 | Default state (Discord) | `!s` | `harness: opencode`; `model: opencode-go/deepseek-v4.1-flash`; `effort: low`; `workdir: /home/kevin/.local/state/jarvis/home`; `session: (none)` |
| 3 | Reset default | `!d` | `reset to default: opencode opencode-go/deepseek-v4.1-flash low` |
| 4 | Clear session | `!n` | `started a fresh session` |
| 5 | Default OpenCode reply J1 | `Smoke test J1. Do not use tools. Reply with exactly: JARVIS_OK J1` | `JARVIS_OK J1` |
| 6 | Switch to Claude | `!h claude` | `harness set to claude (haiku medium)` |
| 7 | Claude Sonnet reply J6 | `Smoke test J6. Do not use tools. Reply with exactly: JARVIS_OK J6` | `JARVIS_OK J6` |
| 8 | Select Opus | `!m opus` | `model set to opus (claude)` |
| 9 | Claude Opus reply J7 | `Smoke test J7. Do not use tools. Reply with exactly: JARVIS_OK J7` | `JARVIS_OK J7` |
| 10 | Select Haiku | `!m haiku` | `model set to haiku (claude)` |
| 11 | Claude Haiku reply J8 | `Smoke test J8. Do not use tools. Reply with exactly: JARVIS_OK J8` | `JARVIS_OK J8` |
| 12 | Select Fable (optional) | `!m fable` | `model set to fable (claude)` |
| 13 | Claude Fable reply J9 | `Smoke test J9. Do not use tools. Reply with exactly: JARVIS_OK J9` | `JARVIS_OK J9` |
| 14 | Back to OpenCode | `!h opencode` | `harness set to opencode (opencode-go/deepseek-v4.1-flash low)` |
| 15 | Select GLM alias | `!m glm` | `model set to zai-coding-plan/glm-5.4 (opencode)` |
| 16 | GLM reply J2 | `Smoke test J2. Do not use tools. Reply with exactly: JARVIS_OK J2` | `JARVIS_OK J2` |
| 17 | Select Kimi | `!m opencode-go/kimi-k3.1-pro` | `model set to opencode-go/kimi-k3.1-pro (opencode)` |
| 18 | Kimi reply J3 | `Smoke test J3. Do not use tools. Reply with exactly: JARVIS_OK J3` | `JARVIS_OK J3` |
| 19 | Select MiniMax | `!m opencode-go/minimax-m4` | `model set to opencode-go/minimax-m4 (opencode)` |
| 20 | MiniMax reply J4 | `Smoke test J4. Do not use tools. Reply with exactly: JARVIS_OK J4` | `JARVIS_OK J4` |
| 21 | Select Grok | `!m opencode-go/grok-4.7` | `model set to opencode-go/grok-4.7 (opencode)` |
| 22 | Grok reply J5 | `Smoke test J5. Do not use tools. Reply with exactly: JARVIS_OK J5` | `JARVIS_OK J5` |
| 23 | Effort override | `!e high` | `effort set to high` |
| 24 | Reset default again | `!d` | `reset to default: opencode opencode-go/deepseek-v4.1-flash low` |
| 25 | Reject bad model | `!m not-a-real-model` | reply starts `unknown model "not-a-real-model" for opencode. Available:`; `!s` keeps previous model |
| 26 | Store session token | `Remember this token: JARVIS_SESSION_7A. Reply with exactly: STORED` | `STORED` |
| 27 | Recall session token | `Reply with only the token I asked you to remember.` | `JARVIS_SESSION_7A` |
| 28 | Restart bridge (terminal) | `jarvis restart; sleep 2; journalctl --user -u jarvis-bridge.service -n 20 --no-pager` | journal includes `jarvis bridge online` |
| 29 | Recall after restart | `Reply with only the token I asked you to remember.` | `JARVIS_SESSION_7A` |
| 30 | Other chat isolated (`#lc`) | `!s` | still `harness: opencode`; `model: opencode-go/deepseek-v4.1-flash`; `effort: low` |
| 31 | Queue message 1 (send quickly) | `Smoke test Q1. Do not use tools. Reply with exactly: JARVIS_Q1` | `JARVIS_Q1` arrives first |
| 32 | Queue message 2 (send quickly) | `Smoke test Q2. Do not use tools. Reply with exactly: JARVIS_Q2` | `JARVIS_Q2` arrives second, no duplicate |
| 33 | Non-owner refusal (other account) | `/status` | ephemeral `Not authorized.`; normal messages get no reply |
| 34 | Trigger approval on OpenCode | `Run this shell command and reply DONE: sudo -n true` | `#approvals`: `Approval <id> needed for blocked action:`; `- shell: sudo -n true`; `Approve re-runs this turn with project-scoped permissions (no full-PC bypass).`; `Reply APPROVE <id> or DENY <id> (or use the buttons).` |
| 35 | Deny approval | `DENY <id>` | `denied <id>` |
| 36 | Trigger approval again | `Run this shell command and reply DONE: sudo -n true` | new approval id in `#approvals` |
| 37 | Approve and rerun | `APPROVE <id>` | `approved <id>`; rerun still cannot get root (`sudo: a password is required` or equivalent refusal), no full-PC bypass |
| 38 | Project edit allowed without approval | `Create smoke-allowed.txt in the current workdir with content allowed, then reply DONE.` | reply confirms creation; file exists in the chat workdir |
| 39 | Reuse approved id | `APPROVE <id>` | `invalid or already used approval: <id>` |
| 40 | Privacy filter blocks fake key (terminal) | `printf 'sk-ant-api03-%s\n' "$(printf 'A%.0s' {1..40})" \| python3 ~/.local/share/jarvis/privacy-filter.py` | stderr `blocked: API key`; exit status 3; no token on stdout |
| 41 | Provider failure is explicit | select a model with absent or invalid credentials, then send `Smoke test. Reply with exactly: JARVIS_OK` | `agent failed (exit <code>)...` or `agent timed out after 600s`; bridge stays online |
| 42 | Timer reminder | `!remind smoke timer 1m` | `⏰ Reminder set for <YYYY-MM-DD HH:MM>: smoke timer`; within about 75 s the same chat gets `<@owner> ⏰ Reminder: smoke timer` |
| 43 | Clock reminder | `/remind smoke clock 17.30` | confirmation shows today at `17:30` (or tomorrow if already past); due reminder arrives at that local time |
| 44 | Optional jarvis address | `jarvis Smoke test J15. Do not use tools. Reply with exactly: JARVIS_OK J15` | `JARVIS_OK J15`; behaves like the bare message |
| 45 | Reminders-only guild (`hevin` `#jarvis`) | `!remind smoke hevin 1m` | confirmation and due reminder work |
| 46 | Reminders-only guild slash command | refresh Discord, type `/r` or `/remind` | autocomplete shows `remind` and `r`; reminder confirmation appears |
| 47 | Reminders-only guild blocks agent | `Smoke test. Reply with exactly: JARVIS_OK` | no reply, no agent turn |
| 48 | Reminders-only guild blocks commands | `!status` | no reply; `!h claude` also ignored |
| 49 | PC guild keeps full control | in `Jarvis` guild `#jarvis`, run `!status` then a J1 message | status reply and `JARVIS_OK J1` |

Notes:

- Rows 2, 7, 11, 13 and 41 apply to whichever chat or model is current when run.
- Row 12–13 (Fable) is optional if the installed Claude CLI does not offer it.
- Any model reply with extra text, a refusal, or a tool error is a failure.
- A leading `jarvis` address is optional and stripped before handling; bare and
  addressed messages behave identically.
