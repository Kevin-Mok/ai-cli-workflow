# Jarvis /remind

## Purpose

Add a dead-simple Discord reminder: `/remind <description> <time>` (DM fallback
`!remind <description> <time>`) posts a reminder back to the same chat.

## Scope

- Time formats: duration (`15m`, `12h`, `2d`, compound `1h30m`) or military
  clock time (`17:00`, `17.00`, `1700`, `17`). Clock times are local, assume
  today, and roll to tomorrow when already passed.
- Store pending reminders in `~/.local/state/jarvis/reminders.json` (0600).
- Bridge polls every 15 s and delivers due reminders through the privacy filter.
- Slash command `/remind` with `description` and `when` options, alias `/r`.
- No snooze, recurrence, edit, list, or cancel in v1.

## Files

- `dot_local/share/jarvis/reminders.ts` (new pure helpers)
- `dot_local/share/jarvis/reminders.test.ts` (new)
- `dot_local/share/jarvis/bridge.ts` (wire command and timer)
- `dot_local/share/jarvis/commands.json` (register `/remind`)
- `dot_local/share/jarvis/contract.md`, `docs/jarvis.md`,
  `docs/jarvis-smoke-tests.md`, `docs/smoke-tests.md`

## Assumptions

- Pre-existing dirty worktree stays untouched; only scoped files staged.
- Time zone is process local.
- Description is everything before the final whitespace token.
- Slash interactions pass all options in definition order.

## Checklist

- [x] Write RED tests for parsing, storage validation, confirmation text.
- [x] Implement `reminders.ts`; observe GREEN.
- [x] Wire bridge command, interaction option reading, scheduler.
- [x] Update contract and docs.
- [x] Run `bun test`, `rf`, restart bridge, `jarvis setup`, live slash check.

## Verification

- RED: `cd dot_local/share/jarvis && bun test reminders.test.ts` -> 1 fail
  (`Cannot find module './reminders'`).
- GREEN focused: `cd dot_local/share/jarvis && bun test reminders.test.ts` ->
  7 pass, 0 fail, 31 expect calls.
- Full suite: `cd dot_local/share/jarvis && bun test` -> 79 pass, 0 fail, 297
  expect calls across 4 files.
- Launcher: `bash tests/scripts/executable_jarvis_test.sh` -> all 28 checks
  passed, exit 0.
- Live apply: `refresh-config` -> `REFRESH COMPLETE`; `jarvis restart` ->
  service active, journal `jarvis bridge online`.
- Slash registration: `jarvis setup --guild <guild-id>` -> channels kept;
  Discord API lists `remind: description,when` and `r: description,when`.
- Not run live: actual Discord message round-trip. Smoke rows 42-43 in
  `docs/jarvis-smoke-tests.md` cover it.

## Risks

- Discord channel deleted while reminder pending: logs every 15 s and retries
  until channel returns; acceptable for v1.
- Bridge down at due time: reminder fires on next bridge start since due check
  scans all pending reminders.
