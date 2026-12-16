# Reorder Jarvis Discord channels and categories

## Purpose
Order the Jarvis Discord sidebar from most important/used to least: `#jarvis` first, `#bts` last. Keep `jarvis setup` idempotent and make it apply the order to an existing server.

## Context
- `dot_local/share/jarvis/server-layout.json` defines categories and channels.
- `dot_local/share/jarvis/setup-server.ts` creates missing items but never updates positions.
- Live server is on guild `1582831201968980202`, setup already applied.
- Protected: pre-existing dirty files in lc `main` stay untouched.

## Decisions
- Category order: `TALK` (jarvis, lc, tasks), `CONTROL` (approvals), `INBOX` (capture, digest), `SIGNALS` (pr-ready, ci, quota, health, night-runs, incidents), `LATER` (bts).
- `#bts` moves to `LATER` so it is globally last while `#approvals` stays near top.
- `jarvis setup` sends Discord bulk channel-position updates (`PATCH /guilds/{id}/channels`) and moves channels across categories via `parent_id`.
- `LATER` channels remain in `access.json` for the owner.

## Checklist
- [x] Add failing test for layout reorder and cross-category move.
- [x] Implement bulk position sync in `setup-server.ts`; update layout JSON and docs.
- [x] Run setup tests, full bun tests, launcher test; apply `rf`; run `jarvis setup` on live guild and verify order.
- [x] Commit and push scoped files.

## Verification Evidence
- RED: new reorder test failed before position sync (category order unchanged).
- GREEN: `bun test setup-server.test.ts` 8 pass, 67 expect calls.
- Installed suite `cd ~/.local/share/jarvis && bun test` 63 pass, 0 fail.
- `bash tests/scripts/executable_jarvis_test.sh` all launcher tests passed.
- Live `jarvis setup --guild 1582831201968980202`: all items kept, no creates/deletes.
- Live Discord GET order: TALK (jarvis, lc, tasks), CONTROL (approvals), INBOX (capture, digest), SIGNALS (pr-ready, ci, quota, health, night-runs, incidents), Text Channels, Voice Channels, LATER (bts).
- First live patch attempt returned `Only one channel can have a parent_id modified at a time`; fixed by moving channels via `PATCH /channels/{id}` before bulk positions and added mock guard/test.

## Verification
- `bun test setup-server.test.ts` passes including order test.
- `cd dot_local/share/jarvis && bun test` passes.
- `bash tests/scripts/executable_jarvis_test.sh` passes.
- Live setup rerun keeps all channels (`created=no`), list order matches layout.

## Risks
- Discord position API uses per-category channel positions and global category positions.
- Reorder patch must not delete or recreate channels; IDs and webhooks stay.
