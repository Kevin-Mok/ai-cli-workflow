# Claude usage notifier repeats the same Discord message every few minutes

- Date: 2026-12-17
- Status: verified_fix (2026-12-17)
- Root-cause confidence: confirmed
- Component: `dot_local/bin/executable_claude-usage-notify`
- Scope: `claude-usage-notify` Discord usage alerts for all providers

## Symptom

The usage notification channel fired repeatedly with unchanged quota text while
the owner was idle, roughly every 5–10 minutes.

## Impact

Repeated identical Discord notifications created noise with no real quota
change or new reset window.

## Evidence

- Channel `1583188691088838729` is configured as `channelId` in
  `~/.config/jarvis/claude-usage-notify.json`; `claude-usage-notify.timer` runs
  every 5 minutes.
- Live `quota-axi --json --max-age 4m` showed Codex `window:720h` `resetsAt`
  had moved by one second from the saved state (`2027-01-11T16:14:51.000Z` to
  `2027-01-11T16:14:52.000Z`) while bucket and used percentage stayed `2`/`21`.
- `plan_update` compared `resetsAt` with exact string equality, so the drift
  emitted a `new window` change on each poll; `compose_message` rendered the
  same minute-level reset text.
- Postmortem-memory lookup query
  `usage notify repeated every 5 minutes same message resetsAt drift` returned
  no applicable finding (matches were unrelated); proceeded with fresh
  reproducer and evidence.
- New regression test
  `test_plan_update_ignores_small_reset_time_drift` failed before the fix and
  passed after it.

## Root cause

Codex recalculates the 720-hour window reset timestamp with second-level drift.
Exact `resetsAt` string comparison misclassified that drift as a reset/new
window, triggering an alert even though the window and usage did not change.

## Remedy

- Added `reset_changed()` with a 1-hour tolerance for timestamp drift when
  comparing parsed `resetsAt` values; unparseable values still compare exactly.
- Updated stored `resetsAt` to the latest observed value without alerting.
- Added regression coverage for small reset drift.

## Verification

- RED: new drift regression test failed before the change.
- GREEN: `python3 -m unittest tests.test_claude_usage_notify -v` -> 10 tests OK.
- Live script copied to `~/.local/bin/claude-usage-notify`; live run exited 0
  with no alert (only stale claude skip) and state moved to `16:14:52Z`;
  `--dry-run` afterwards produced no message lines.
- `refresh-config` was not run because pre-existing protected template drift
  blocks it; targeted install verified live copy matches source byte-for-byte.

## Remaining limits

Drift tolerance is one hour; a genuine reset that moved `resetsAt` by less than
one hour without crossing usage thresholds would be treated as the same window.
