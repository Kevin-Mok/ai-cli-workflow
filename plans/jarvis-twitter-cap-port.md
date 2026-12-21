# Jarvis Twitter Cap Port

## Purpose and observable outcome

Port `/home/kevin/coding/twitter-cap-bot` into the Jarvis Discord bridge as a
native opt-in TypeScript capability named `twitter-cap`.

Observable outcome:

- `twitter-cap` is an opt-in Jarvis capability in `ALL_CAPABILITIES` and
  `OPT_IN_CAPABILITIES`, enabled through Jarvis access policy.
- Enabled guilds count channel messages in SQLite, enforce daily caps with
  timezone rollover, keep sticky dashboards, honor personal caps/exemptions/
  reset windows, and clean up Pistol/Saucy reply pairs like the Python bot.
- `/cap_channel`, `/cap_reader`, `/cap_source`, `/cap_user`, `/cap_default`,
  `/cap_clear`, `/cap_status`, `/cap_reset`, `/cap_help`, reset confirmation
  buttons, and `@bot channel here|#channel|id` work inside Jarvis with the
  same permission checks and messages, without owner-only gating.
- Reader jump state, reaction tracking, history reconciliation, and restart
  recovery are ported and persisted per guild.
- A migration script imports existing `guild_data/<guildId>/{config.json,
  data.sqlite3}` without modifying legacy files and strips legacy bot tokens.
- Existing `twitter-cap-bot.service` and `jarvis-bridge.service` remain
  untouched during implementation; cutover notes describe the later switch.

## Current context, relevant files, scope boundaries

- Repo: `/home/kevin/linux-config`; no worktree created.
- Initial HEAD: `0ae11c3` (recorded at execution start; the original plan text named `c877e48`).
- Protected pre-existing dirty state in `/home/kevin/linux-config`:
  modified `README.md`, `docs/smoke-tests.md`, `dot_config/opencode/opencode.json`;
  untracked `docs/agy-runner.md`, `dot_local/bin/executable_agy-runner`, `os`,
  `plans/agy-headless-runner.md`, `subprocess`, `sys`, `tests/test_agy_runner.py`.
- Protected pre-existing dirty state in `/home/kevin/coding/twitter-cap-bot`:
  modified `README.md`; untracked `docs/postmortem/2026-10-07-saucybot-prompt-sandbox.md`,
  `prompts/saucybot-outage-tweet-counting.md`.
- Relevant source: `dot_local/share/jarvis/bridge.ts`, `commands.json`,
  `setup-server.ts`, `tweet-unfurl.ts`, tests, `contract.md`, `docs/jarvis.md`,
  `docs/smoke-tests.md`.
- Python reference: `bot.py`, `guild_bot.py`, `reader_jump.py`,
  `restart_recovery.py`, `tweet_pairs.py`, `dashboard.py` and tests in
  `/home/kevin/coding/twitter-cap-bot`.
- Live legacy data (read-only): `guild_data/401422081025245184` and
  `guild_data/430798446723727367`; legacy configs contain a bot token that must
  never be copied into Jarvis state or committed.
- Non-goals: changing the standalone Python bot, stopping either live service,
  changing live `access.json`, or committing secrets/databases/`guild_data/`.

## Assumptions and decisions

- New TypeScript modules live beside `bridge.ts`: `cap-store.ts`,
  `cap-tracker.ts`, `cap-dashboard.ts`, `cap-reader.ts`, `cap-recovery.ts`,
  `cap.ts`, plus CLI `cap-migrate.ts`; bridge wiring stays thin.
- SQLite uses `bun:sqlite` with `safeIntegers: true`; snowflakes are BigInt for
  DB binding and decimal strings at module interfaces. Legacy config JSON is
  parsed with exact integer tokens so 19-digit IDs do not lose precision.
- Jarvis state path is `JARVIS_STATE_DIR` (default `~/.local/state/jarvis`) /
  `twitter-cap/guilds/<guildId>/{config.json,data.sqlite3}`; configs store no
  Discord token.
- Policy gating: `twitter-cap` must be present in capabilities for the guild or
  channel. Cap commands map to this capability in `canRunCommand`; non-owner
  counting/interactions only run when the capability is present.
- `commands.json` defines `/cap_*` commands; `buildCommands` gains `integer`
  (Discord type 4) and `channel` (type 7, guild text) option mapping and
  optional per-command `default_member_permissions` so member helpers and
  moderator commands have sensible slash visibility while runtime checks
  remain authoritative.
- Message/reaction/delete raw routing uses discord.js `raw` gateway packets;
  intents add `GuildMessageReactions` and partials add Message/Reaction without
  enabling privileged `GuildMembers`.
- Migration is explicit (`bun cap-migrate.ts --from ...`), preserves legacy
  files, skips existing destination guilds unless `--force`, and strips tokens.
  `JARVIS_CAP_LEGACY_DIR` may opt into migration on bridge startup.
- Existing `docs/smoke-tests.md` and `README.md` edits are pre-existing and must
  be preserved while adding only scoped task notes.

## Implementation checklist

- [x] Record initial state/protected files and write this plan.
- [x] Add failing Bun tests for schema/migration/rollover/timezone, caps,
      exemptions, resets, Pistol/Saucy cleanup, dashboard, reader jump,
      recovery, `/cap_*`, setup, command sync, and capability gating (RED).
- [x] Implement store + exact JSON integer helpers and legacy migration.
- [x] Implement tracker, dashboard, reader jump, and restart recovery.
- [x] Implement cap manager/controller: guild lifecycle, setup, slash commands,
      reset buttons, raw delete/reaction routing, refresh loop.
- [x] Wire `bridge.ts`, `setup-server.ts`, `commands.json` and capability map.
- [x] Update `contract.md`, `docs/jarvis.md`, smoke/cutover docs without
      overwriting pre-existing dirty edits.
- [x] Run focused and full tests, live probes `jarvis test claude` and
      `jarvis test opencode`, apply config, commit and push.

## Risks, edge cases, rollback, protected state

- BigInt snowflake precision loss in legacy JSON/SQLite; tests cover 19-digit
  IDs and existing v1/v2/v3 schema validation.
- Duplicate/racing events: tracker, reader, dashboard serialized with locks/flags;
  idempotent event IDs; history merge only complete snapshots under lock.
- Discord failures: missing message vs delete/edit failure mapped distinctly;
  recovery retries in 30s; bounded scans/timeouts; errors logged without secrets.
- Rollback: new capability opt-in only; remove `twitter-cap` policy to disable.
  Code rollback is revert of this task's commit; legacy data is never modified.
- Protected dirty state listed above is not staged or overwritten.

## Exact verification

Automated (source dir `/home/kevin/linux-config/dot_local/share/jarvis`):

- `bun test cap.test.ts` (focused RED then GREEN; expected all pass)
- `bun test` (full Jarvis suite; expected all pass)
- `bunx tsc --noEmit --allowImportingTsExtensions --moduleResolution bundler --module esnext --target es2022 --types bun cap*.ts bridge.ts setup-server.ts` or `bun build` check for syntax/types (expected success)
- Migration check in tests against temp legacy config/DB, plus optional local
  dry migration to a temp directory (never touching live `guild_data`).

Manual/live:

- `jarvis test claude` and `jarvis test opencode` (both expected healthy).
- `git diff --check`, `git diff --stat`, staged diff review.
- Apply tracked config (`refresh-config` or scoped chezmoi apply if unrelated
  dirty work blocks) and confirm deployed files.
- Never stop `twitter-cap-bot.service` or `jarvis-bridge.service`; cutover
  instructions are documented only.

## Progress, evidence, review notes

- Initial state captured: HEAD `c877e48`; pre-existing dirty files listed above;
  no task files modified yet.
- RED/GREEN evidence: `bun test cap.test.ts` -> 14 pass, 0 fail, 112
  expect() calls after the initial 9-test core suite was already green.
  `bun test` -> 259 pass, 1 skip, 0 fail, 1340 expect() calls across 12 files.
- Migration evidence: `bun cap-migrate.ts --from
  /home/kevin/coding/twitter-cap-bot --to /tmp/cap-migrate-check --json`
  reported both legacy guilds `migrated`; destination configs contain only
  `channel_id`, `cap`, and `timezone`, and contain no token. Legacy
  `guild_data` was not modified.
- Type evidence: strict `tsc` with bun-types reports no errors in `cap.ts` or
  `cap-migrate.ts`; remaining reports are pre-existing in `setup-server.ts`
  (REST `/${string}` typing) and `tweet-unfurl.ts` (`FxTweetResult.code`).
- Command sync evidence: `setup-server.test.ts` now expects 37 registered
  names including the 9 cap commands, admin-only visibility for ordinary
  commands, and explicit `default_member_permissions` for member-visible cap
  help/status.
- Review notes: cap state is opt-in; no live service was stopped, no live
  `access.json` changed, and no `guild_data` or secret was committed.
