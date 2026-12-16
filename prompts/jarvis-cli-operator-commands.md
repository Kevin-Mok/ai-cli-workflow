# Add Jarvis CLI operator subcommands

Add the full operator subcommand set to `dot_local/bin/executable_jarvis` so
Kevin can check and exercise the Discord bridge from a terminal without opening
Discord.

## Required behavior

Add these commands to the existing launcher, preserving current behavior:

- `jarvis doctor`: one-shot health table. Checks and reports each item:
  - `~/.config/jarvis/.env` exists, contains `DISCORD_BOT_TOKEN=`, and mode is `0600`
  - `access.json` has a non-empty `owner`
  - `~/.local/state/jarvis/guild-id` exists and is non-empty
  - `jarvis-bridge.service` is active
  - legacy Firstmate Discord plugin is not running (reuse the existing cwd/cmdline detection)
  - `bun`, `opencode`, and `claude` are executable on `PATH`
  - `privacy-filter.py` rejects a fake bot token (nonzero exit)
  - every webhook URL in `webhooks.env` answers a `GET` request (never `POST`)
  - the user journal has a recent `jarvis bridge online` line
  Exit nonzero when any check fails.
- `jarvis test [opencode|claude]`: live adapter round-trip without Discord. Default
  harness is `opencode`. Use a throwaway temp workdir and `buildArgv`, `buildEnv`,
  `parseOutput`, and `loadHarnesses` from `bridge.ts`. Run two turns with session
  resume; both must use the safe permission profile (no approved flags). Ask the
  agent to run `touch <PROBE_FILE>` and assert the tool was denied and the file
  was not created. Report pass/fail and exit nonzero on failure. Show elapsed
  progress on stderr while adapters run.
- `jarvis logs [-f]`: wrap `journalctl --user -u jarvis-bridge.service`; support
  follow mode. Reject unknown arguments with exit 2.
- `jarvis sessions [--reset <chat>]`: list `sessions.json` entries in a table;
  `--reset <chat>` removes that chat's entry and writes the JSON back with mode
  `0600`. Warn when the bridge is active so the operator restarts it to apply.
- `jarvis approvals`: list `approvals.json` entries with id, status
  (`pending`, `used`, `expired` using the 24h TTL), chat, created time, and prompt.
- `jarvis ping <key>`: send a clear test line to the named webhook channel through
  the existing `jarvis post` path (including privacy filtering).

## Output contract

Follow `references/cli-and-shell.md` and the `cli-output` skill:

- Human output has an emoji-headed title/sections, aligned columns, and plain
  language status words.
- Support `--plain` (ASCII, no color, no emoji) on every new command.
- Respect `NO_COLOR`; only emit ANSI color when stdout is a TTY.
- Keep default output lines within 120 display columns; truncate or wrap wide
  fields deliberately.
- Raw diagnostics stay behind `--details`; default failures name the action.
- `--help` documents all new commands.

## Constraints

- Work only in the dedicated worktree; never touch pre-existing dirty files on
  `main`.
- Write failing regression tests first in `tests/scripts/executable_jarvis_test.sh`
  plus focused Bun tests for any new TypeScript probe module, then implement.
- Keep `bridge.ts` public behavior unchanged.
- Use env overrides (`JARVIS_CONFIG_DIR`, `JARVIS_STATE_DIR`, `JARVIS_HOME`,
  `JARVIS_PROC_ROOT`, `JARVIS_PLAIN`) for test isolation.
- Update `docs/jarvis.md`, `docs/smoke-tests.md`, the shared contract if paths or
  behavior change, and the ExecPlan in `plans/jarvis-cli-ops.md`.
- Run `bash tests/scripts/executable_jarvis_test.sh`, `bun test` in
  `dot_local/share/jarvis`, and `shellcheck dot_local/bin/executable_jarvis`.
