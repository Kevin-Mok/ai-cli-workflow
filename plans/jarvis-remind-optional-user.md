# Jarvis /remind optional user

## Purpose

Allow `/remind` (alias `/r`) to target an optional other Discord user. When the
user option is omitted, the reminder targets the invoking owner as before.

## Scope

- Add optional `user` Discord USER option to `commands.json` after `description`
  and `when`.
- Map command option type `user` to Discord option type `6` in `setup-server.ts`.
- Read USER options as user ids in the bridge and pass them to reminder storage.
- Persist optional `target` user id in `reminders.json`; old records without
  `target` keep targeting the owner.
- Mention the target user on delivery in guild channels; default delivery stays
  unchanged.
- Support a leading Discord mention on `!remind`/`!r` as the optional target.
- Update contract, user docs, smoke tests, and tests.

## Assumptions

- Only the owner can invoke commands; target defaults to the invoking user id.
- Existing reminder records and default self-reminder behavior stay compatible.
- Pre-existing dirty worktree files stay untouched; only scoped files commit.

## Checklist

- [x] Write RED tests for reminder target persistence and command USER option.
- [x] Implement optional target in `reminders.ts`, `commands.json`, `setup-server.ts`, `bridge.ts`.
- [x] Update docs and plan verification evidence.
- [x] Run focused and full jarvis tests.

## Verification

- RED: `cd dot_local/share/jarvis && bun test reminders.test.ts setup-server.test.ts`
  -> 3 fail (missing target field, missing user option, type 3 instead of 6).
- GREEN focused: same command -> 17 pass, 0 fail, 110 expect calls.
- Full suite: `cd dot_local/share/jarvis && bun test` -> 91 pass, 0 fail,
  353 expect calls across 4 files.
- Live Discord slash registration/round-trip not run; smoke rows 37a-37b cover it.

## Risks

- Existing reminders without `target` default to owner on delivery.
- Discord slash command registration refreshes on bridge start for guilds with
  capability policies or via `jarvis setup` for others.

## Follow-up: `both` option

- Boolean `/remind both:true` also pings the two users in
  `REMINDER_PING_USERS` (`reminders.ts`), alongside the target user.
- Stored as `pingUsers` on the reminder; confirmation lists all pinged users.
- Commits: `feat(jarvis): add ping option to remind`, then
  `feat(jarvis): rename remind ping option to both`.
- Verification: `cd dot_local/share/jarvis && bun test` -> 92 pass, 0 fail,
  358 expect calls across 4 files.
- Live Discord round-trip not run; bridge restarted and command sync logged
  for both guilds.
