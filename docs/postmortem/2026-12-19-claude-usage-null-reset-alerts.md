# Claude usage notifier alerts on idle null-reset transitions at 0% used

- Date: 2026-12-19
- Status: verified_fix (2026-12-19)
- Root-cause confidence: confirmed
- Component: `dot_local/bin/executable_claude-usage-notify`
- Scope: `#usage-alert` Claude reset notifications

## Symptom

Two unsolicited Claude usage alerts posted to Discord `#usage-alert` while the
owner was idle: at 01:25 EST with status `reset`, session `0% used · reset
unknown`, week `1% used`; then at 13:20 EST with status `reset`, session `0%
used · resets Dec 19 18:10 EST`, week `1% used`.

## Impact

Useless Discord noise in `#usage-alert` with no meaningful usage change.

## Evidence

- systemd journal showed `claude-usage-notify.service` runs at 01:25:16 and
  13:20:15 EST, matching the two Discord post timestamps.
- Live `quota-axi --json --max-age 4m` returned Claude `five_hour` `resetsAt`
  `2026-12-19T23:10:00+00:00` (18:10 EST) and `seven_day`
  `2026-12-24T23:00:00+00:00`; state held the same values and `used` 0/1.
- `reset_changed()` compared missing and present timestamps as changed, so the
  `resetsAt` transition to `null` at 01:25 and back to `23:10Z` at 13:20 both
  emitted `new window`.
- `plan_update()` emitted `new window` even when prior `used` was 0, yielding
  `reset` alerts at 0%/1% usage.
- Postmortem-memory lookup query
  `usage notify reset null resetsAt 0% Discord` matched
  `local-claude-usage-notify-reset-drift-repeat`; that fix is not applicable to
  missing-timestamp transitions, so a fresh reproducer was used.
- New regression tests failed before the fix (2 failures, 13 tests) and passed
  after it.

## Root cause

`resetsAt` can be `null` for an idle/unstarted Claude session window. The
notifier treated any `null <-> timestamp` transition as a new window, and also
announced resets when previous usage was already 0%.

## Remedy

- `reset_changed()` now returns false when either `resetsAt` value is missing,
  updating state silently instead of alerting.
- `plan_update()` only emits `new window` when the previous `used` value is
  above 0; otherwise it falls through to normal 10% bucket-crossing detection.

## Verification

- RED: new tests failed before the change (2 failures, 13 tests).
- GREEN: `python3 -m unittest tests.test_claude_usage_notify -v` -> 13 tests OK.
- `refresh-config` completed; live `~/.local/bin/claude-usage-notify` matched
  tracked source byte-for-byte (`cmp`).
- Live `claude-usage-notify --dry-run` exited 0 with no message output.

## Remaining limits

Genuine resets from 0% used are silent until a 10% threshold crossing. A new
window that starts already above a 10% boundary after 0% usage reports a
threshold update rather than a reset.
