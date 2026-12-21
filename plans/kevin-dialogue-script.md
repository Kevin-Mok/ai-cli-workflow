# Kevin 1 / Kevin 2 Discord dialogue script

## Purpose and observable outcome

Add a reusable `kevin-dialogue` CLI that generates a short Discord banter
between `Kevin 1` and `Kevin 2` in Kevin's private voice, alternating lines and
prefixing every message with `Kevin 1: ` or `Kevin 2: `. The caller chooses the
total message count and one or more topics; the script posts the lines in order
to a configured Discord channel, or prints them with `--dry-run`.

## Current context

- The private `me` persona lives in the private personalities checkout at
  `~/coding/jarvis-personalities/personas/me.md` (0600, untracked; config-path
  fallback). It is read at runtime and never copied into the repository.
- Jarvis config lives under `JARVIS_CONFIG_DIR` (`~/.config/jarvis`), state
  under `JARVIS_STATE_DIR` (`~/.local/state/jarvis`), and installed shared
  scripts under `JARVIS_HOME` (`~/.local/share/jarvis`).
- The bot token is read from `DISCORD_BOT_TOKEN` in `$JARVIS_CONFIG_DIR/.env`
  or the process environment. Discord outbound text passes through
  `privacy-filter.py` (fail closed).
- A one-off 20-message dialogue was already posted manually through Discord
  REST. No reusable script exists yet.
- Runnable chezmoi commands live in `dot_local/bin/executable_<name>`.

## Prior art

GitHub repository searches for Discord multi-persona/dialogue scripts returned
zero relevant results. No external code is borrowed.

| Source | Borrow | Avoid |
|---|---|---|
| Existing Jarvis `tweet-unfurl.ts` OpenCode JSONL runner | One-shot `opencode run --standalone ... -m ... --format json --archived` with all tools denied via `OPENCODE_CONFIG_CONTENT` | Network/tool use; no chat session state is needed |
| Existing `jarvis post` flow | Read token from private `.env`; pass outbound text through `privacy-filter.py` before sending; `allowed_mentions` with no pings | Hardcoded channel or webhook IDs in the repo |
| Existing executable Python CLIs (`ai-usage`, `zai-quota`) | Python 3 stdlib only, `argparse`, importable functions for tests, `--plain`/`--json` output | Any external Python dependency |

## Assumptions and decisions

- Script location: `dot_local/bin/executable_kevin-dialogue`, installed as
  `~/.local/bin/kevin-dialogue` by chezmoi. Private live config lives at
  `$JARVIS_CONFIG_DIR/kevin-dialogue.json` with `{"channel": "<id-or-name>"}`
  (0600); no real channel or guild ID is committed.
- CLI: `kevin-dialogue [--messages N] [--topic TOPIC ...] [TOPIC ...]`.
  `--messages` defaults to 20 and accepts 1-100. Topics may be supplied by
  repeating `--topic`/`-t` or as positional arguments; at least one topic is
  required. Odd positions are `Kevin 1`, even positions are `Kevin 2`.
- Channel precedence: `--channel` > `JARVIS_KEVIN_CHANNEL` > private
  `kevin-dialogue.json` `channel` > error. A numeric value is used as a
  channel ID; a non-numeric value resolves by exact case-insensitive channel
  name across the bot's guilds. `--dry-run` does not resolve a channel or need
  a token.
- Persona precedence: `--persona` > `JARVIS_ME_PERSONA_FILE` >
  `$JARVIS_PERSONALITIES_DIR/personas/me.md` (default checkout under
  `~/coding/jarvis-personalities`) > `$JARVIS_CONFIG_DIR/personality-me.md`.
  Missing/empty persona fails with an actionable error.
- Model default: `opencode-go/deepseek-v4.1-flash#low`; overridable by
  `--model` or `KEVIN_DIALOGUE_MODEL`. The generator runs one tool-less
  `opencode run` call in an empty temporary workdir with an empty isolated
  `XDG_CONFIG_HOME`, requests a JSON array of exactly N plain strings, and
  strips any model-added speaker prefixes before the script adds canonical
  `Kevin 1: ` / `Kevin 2: ` prefixes.
- Discord posting uses `POST /channels/{id}/messages` with
  `allowed_mentions: {"parse": []}`, default 1.5 s spacing (`--delay`), and
  retries HTTP 429 using `retry_after` (bounded attempts). `--dry-run`,
  `--json`, `--plain`, `--quiet`, and `--timeout` are supported. Errors go to
  stderr; usage errors exit 2; privacy-filter blocks exit 4.
- Progress goes to stderr and includes emoji by default, plain ASCII with
  `--plain`, and periodic elapsed lines during slow generation/post waits.
  `--json` emits only JSON on stdout.
- Rollback: remove the script/tests/docs/plan in the focused commit and delete
  the private `kevin-dialogue.json` if no longer wanted. Private persona is not
  touched.

## Protected dirty state

Pre-existing and not to be staged or modified:
`M dot_config/opencode/opencode.json`, untracked `os`, `subprocess`, `sys`.
`chezmoi status` shows `MM .config/opencode/opencode.json` and live config is
newer than the repo source, so `refresh-config` would import unrelated local
changes; use a scoped `chezmoi apply` for the new script instead.

## Implementation checklist

- [x] Write RED tests in `tests/test_kevin_dialogue.py` for CLI help/validation,
  prompt/generation parsing, alternation/prefixing, dry-run output, privacy
  filtering, posting order/payloads, and HTTP 429 retry.
- [x] Implement `dot_local/bin/executable_kevin-dialogue` with header, safe
  argparse CLI, env/private-config precedence, tool-less generation, privacy
  filter, Discord REST posting, retries, and human/plain/JSON output.
- [x] Create private `~/.config/jarvis/kevin-dialogue.json` (0600) with the
  target channel ID; keep it untracked.
- [x] Update `docs/jarvis.md`, `dot_local/share/jarvis/contract.md`, and
  `docs/smoke-tests.md` with usage, private config path, and manual checks.
- [x] Run focused tests (RED then GREEN), live dry-run smoke, scoped chezmoi
  apply, and a real short Discord post; verify installed script matches source.
- [x] Commit intended files only and push via fetch-rebase-push.

## Verification

- RED: `cd /home/kevin/linux-config && python3 -m unittest tests/test_kevin_dialogue.py -v` fails before the script exists.
- GREEN: same command plus broader relevant tests.
- Live: `kevin-dialogue --help`, invalid-argument exit codes, `kevin-dialogue --dry-run --messages 2 --topic smoke`, scoped `chezmoi apply`, and a real post verified through Discord API.
- Git hygiene: `git status --short`, `git diff --stat`, staged diff only includes intended files.

## Progress and review notes

- Initial state captured: existing Jarvis HEAD `62fdb1f`; pre-existing dirty
  files listed above.
- No external prior art found; existing Jarvis OpenCode runner and privacy
  filter are the reusable local patterns.
- RED: `python3 -m unittest tests/test_kevin_dialogue.py -v` failed before the
  script existed (missing file assertions across 13 failures and 1 error).
- GREEN: after implementation the same command passed all 14 tests.
- Private `~/.config/jarvis/kevin-dialogue.json` created with mode `0600`
  pointing at the target channel id; no channel id or persona text added to the
  repository.
- Applied only the new script with `chezmoi apply "$HOME/.local/bin/kevin-dialogue"`;
  `cmp` confirmed the installed file matches the source. Full `refresh-config`
  was intentionally skipped because unrelated `opencode.json` live/repo drift
  would be imported.
- Live smoke: installed `--help` exited 0; missing topic exited 2 with the
  usage error; `--dry-run --messages 2 --topic smoke --plain --quiet` printed
  `DRY RUN`, one `Kevin 1:` line, and one `Kevin 2:` line. A real
  `--messages 2 --topic smoke --delay 0 --json --quiet` run posted two messages
  with ids `1584275941176119473` and `1584275942400860302` to channel
  `1582846931049128007` (`posted: 2`).
- Review note: the script stays stdlib-only, fails closed on privacy-filter
  errors, never logs the token, disables mention parsing, retries 429s, and
  leaves unrelated dirty work untouched.
