# Jarvis posted two daily tweet dashboards

## Symptom

On 2026-12-21 at 13:15 EST, `#twitter` in guild `430798446723367`
(channel `443954787038265344`) held two `📊 Daily tweet summary` messages.
Both showed `6 tweets sent · 📥 6 retained · 🎯 cap 50`; only the lower copy
carried Discord's `(edited)` marker, so both were real messages, not one edited
message rendered twice.

## Impact

- Duplicate sticky counters stayed pinned to the channel until a human deleted
  one; the JARVIS bot could not remove the upper copy.
- The bridge restarted repeatedly between 13:02 and 13:15, so the channel is
  the visible face of a startup/restart race, not of ordinary steady-state
  refresh.
- No tweets, counters, or cap enforcement were lost.

## Evidence

- `journalctl --user -u jarvis-bridge` shows clean, sequential restarts at
  13:13:49, 13:14:36, 13:15:19, and 13:15:24, with
  `cap: recovered today's surviving messages in channel 443954787038265344`
  after each. No overlapping processes.
- Live `~/.local/state/jarvis/twitter-cap/guilds/430798446723727367/data.sqlite3`
  `status` table held exactly one row: `1584635456107323464`, snowflake time
  13:15:33.839. The upper dashboard was absent from the table, so the bridge
  could not see or delete it.
- No `cap: could not remove old counter` warning was logged that day, so the
  delete path did not run for that copy at all.
- Postmortem memory lookup:
  `duplicate dashboard sticky counter sent twice restart` matched
  `ext-reader-event-cache-latency` (sticky publication after offline gaps) and
  `ext-content-filter-counter-reconciliation` (counter merge rules). Both
  describe steady-state publication, neither covers a send whose result is lost
  during shutdown, so a fresh reproducer was required. Recorded as partial
  match only.

## Root cause

`Dashboard.repost()` in `cap-dashboard.ts` sends the new counter, then checks
`tracker.retired` **before** `store.rememberStatus(messageId, ...)`. A
`SIGTERM` from `systemctl restart` that lands between the Discord send
completing and the status row insert leaves a real dashboard message with no
local record. The next process sends its own copy; the orphan is invisible to
`store.statusIds()`, so every later repost skips its deletion. The unedited
orphan and the tracked, later-edited copy match the screenshot exactly.

## Resolution

- Added `Dashboard.reconcile(channel, botId)`, called once per controller from
  `CapService.tick()` before the first dashboard request. It scans the newest 20
  channel messages, finds bot-authored `📊 Daily tweet summary` copies, adopts
  the newest as the tracked status row, and deletes every older duplicate.
- Delete failures log and keep the row for the next repost; `MissingMessage`
  forgets it. Reconciliation never runs twice per controller.
- `published` resets to `-1` and `batchIds` re-points at the adopted copy, so the
  next refresh edits it instead of sending another message.

## Verification

- RED: `bun test cap.test.ts` failed all three new cases with
  `TypeError: dashboard.reconcile is not a function`.
- GREEN: `bun test dot_local/share/jarvis` → 289 pass, 1 skip, 0 fail
  (1477 expects, 13 files); `cap.test.ts` 33 pass, including
  `adopts the newest dashboard and deletes untracked duplicate copies`,
  `keeps the tracked dashboard and deletes only orphan copies`, and
  `leaves the channel alone when no dashboard is found`.
- Type check of `cap-dashboard.ts` and `cap.ts` reports no new diagnostics; the
  remaining `bun:sqlite`/`cap-recovery.ts` diagnostics are pre-existing and
  environment-related (`tsc` 4.8 cannot read Bun's type package).
- Live activation is pending the next bridge restart: expect
  `cap: adopted existing counter ...` in the journal and one dashboard in
  `#twitter`. The currently duplicated live channel needs one manual delete of
  the untracked upper copy.

## Follow-up

- If adopted-copy edits ever fail to clear a duplicate, inspect the journal for
  `could not remove duplicate counter ...` before deleting by hand.
- Keep the send/record gap in mind for any future `repost` refactor; the
  reconciliation pass is the repair, not a replacement for recording promptly.

- Findings: `local-jarvis-dashboard-orphan-status`.
