# Handoff: Jarvis CLI health, status and test commands

Written 2026-12-16 13:53 EST. Every claim below was true then and may have moved
on. Check live state (`git log`, `jarvis status`, `systemctl --user`) before
acting on it.

## Next session's goal

Add operator subcommands to the `jarvis` CLI so Kevin can check and exercise
the Discord bridge without opening Discord. Use the `metaprompt` skill first to
turn this goal into a saved prompt under `prompts/`, then build test-first.

Candidate subcommands. None exist yet. Pick the scope with Kevin:

- `jarvis doctor`: one-shot health table. It checks:
  - token file present and mode 0600; `access.json` owner set
  - `guild-id` present; `jarvis-bridge.service` active
  - legacy Firstmate plugin not running
  - `bun`, `opencode`, `claude` on PATH
  - privacy filter blocks a fake token
  - each webhook URL answers a GET (no POST)
  - recent `jarvis bridge online` in the journal
- `jarvis test [opencode|claude]`: live adapter round-trip without Discord.
  - It sends two turns with session resume, a "touch PROBE_FILE" denial, and asserts no file was created.
  - The logic matches the throwaway probe used before shipping, which imported `buildArgv`/`buildEnv`/`parseOutput` from `bridge.ts`.
- `jarvis logs [-f]`: wraps `journalctl --user -u jarvis-bridge.service`.
- `jarvis sessions [--reset <chat>]` and `jarvis approvals`: read state JSON.
- `jarvis ping <key>`: posts a test line to a signal channel via `jarvis post`.

Output must follow the repo CLI rules (`references/cli-and-shell.md`, `cli-output` skill): emoji hierarchy, aligned columns, `--plain`, `NO_COLOR`.

## Current state (verified 2026-12-16)

- Shipped on lc `main` at `76029c0`, pushed. `rf` applied it.
- `jarvis status` shows `state: active` and a configured guild. The journal shows `jarvis bridge online`.
- The legacy Firstmate `fm-primary` tmux window was killed, so its `bun server.ts` plugin is gone.
- Discord server setup already ran: `~/.config/jarvis/{access.json,channels.json,webhooks.env}` and `~/.local/state/jarvis/guild-id` exist.
- **Not yet verified over real Discord:** messages, slash commands, buttons and approvals. Kevin was about to test `#jarvis`, `/h claude`, `/s`.

## Where things are

- Design, decisions, evidence log: `plans/jarvis-discord-bridge.md`
- Operator doc: `docs/jarvis.md`
- Shared contract (paths, schemas, env names): `dot_local/share/jarvis/contract.md`
- Code:
  - `dot_local/share/jarvis/bridge.ts` (+ `bridge.test.ts`, 52+ tests)
  - `setup-server.ts` (+ test)
  - `harnesses.json`, `commands.json`, `server-layout.json`
  - `privacy-filter.py`
- Launcher: `dot_local/bin/executable_jarvis`, with its test at `tests/scripts/executable_jarvis_test.sh`
- Unit: `dot_config/systemd/user/jarvis-bridge.service`
- Brief review: `prompts/firstmate-harness-agnostic-bridge-review.md`
- Lessons: `tasks/lessons.md` (2026-12-16 entry on headless permission profiles)

## Gotchas learned

- `claude -p --output-format json` prints a JSON event **array** with this user config. The answer is the `type: "result"` element, which `parseOutput` handles.
- The safe claude profile is `--permission-mode default --setting-sources ""`. `acceptEdits` plus Kevin's user allow rules is NOT safe.
- Safe opencode is `run --standalone` + `OPENCODE_CONFIG_CONTENT` with bash/edit `ask`. Headless runs auto-reject those, exit 0, and emit `tool_use` events with `state.status: "error"`.
- Approve re-runs the whole turn with full permissions (claude `bypassPermissions`, opencode `--auto`).
- The legacy plugin process is `bun server.ts` with cwd `.../plugins/fm-discord`. Match it by cwd, not cmdline. Never run both: they share one bot token, so every message gets two replies.
- Rollback: `jarvis stop && fm-firstmate-channels start`.
- lc `main` checkout has ~31 pre-existing dirty or untracked files that are not Kevin's Jarvis work. Never stage them. Work in a `.worktrees/<name>` worktree.

## Out of scope / later

- Signal hook wiring (`#quota`, `#ci`, `#health`, `#night-runs`, `#incidents`, `#digest`, `#pr-ready`)
- `#capture` handler
- `#bts` subagent feed (v2)
- Codex harness (deferred)

## Working conventions

- Swarm: Sonnet medium coordinates. Workers run "1214": `opencode run -m 'opencode-go/deepseek-v4.1-flash#low'`, each in its own worktree. Rerun every worker check and read every diff; a worker passing its own unit tests missed real CLI shapes twice.
- Keep the plan as `plans/<slug>.md` (ExecPlan format) and commit it with the work. Commit and push per repo rules, then run `rf`.

## Suggested skills

- `metaprompt`: compile the CLI task into a saved prompt first
- `cli-output`: before writing any human-facing output
- `mattpocock-skills:tdd`: test-first for each subcommand
- `xqc-swarm`: only if splitting into 2+ parallel 1214 workers
- `commit-session`: ship only this session's files
