# OC session concurrency limit

## Goal

Stop the machine freezing when many OpenCode sessions in `~/coding/blood` stream
at once. Cap how many sessions may run a primary model request at the same
time, globally across every OpenCode location, without killing work.

## Evidence

[2026-12-27 desktop freeze postmortem](../docs/postmortem/2026-12-27-blood-parallel-session-desktop-freeze.md):
two freezes while 5-13 blood sessions ran concurrently; no OOM, no kernel panic,
no GPU Xid; X session restart-looping with a libi3 render-error flood.

## Decision

Server plugin `dot_config/opencode/plugins/session-concurrency-limit.js`.

- Acquires a global slot before each `kind === "primary"` model dispatch
  (`ctx.session.hook("context")`), so subagent runs count too.
- Releases on `http.response` (kind `primary`), `retry`, `session.idle`,
  `session.execution.failed`, and plugin cleanup.
- `title`, `compaction` and `generate` requests are never throttled.
- Slots live in `~/.local/state/opencode/concurrency/slot-<n>.lock` as JSON
  (`pid`, `sessionID`, `time`). Instance per location is possible, so the
  filesystem is the shared truth, not in-process state.
- Default `maxConcurrent` = 3, overridable with `OPENCODE_MAX_CONCURRENT` or the
  plugin `options.maxConcurrent` entry.
- Lease 30 min per slot; a slot whose holder PID is dead or older than the
  lease is reclaimed.
- After 10 min waiting, a session fails open and proceeds, so the cap can never
  wedge a prompt permanently. Every wait/fail-open logs one line to stderr.

## Assumptions

- `ctx.session.hook("context")` and `"http.response"` exist in the installed
  opencode v2.6.7 (same registration style as `opendesign-failover.js`).
- Concurrent model streams are the load that matters; tool calls alone are
  short.

## Risks

- Provider response streaming can continue briefly after `http.response`
  fires, so admission is slightly optimistic; the cap is a safety limit, not an
  exact scheduler.
- A location whose plugin never sees a release leaves one slot until the lease
  expires; other locations still make progress on remaining slots.

## Checkboxes

- [x] Plugin with test helpers
- [x] `tests/test_session_concurrency_limit.py`
- [x] README plugin paragraph
- [x] Apply live with `refresh-config`, prove the plugin loads
- [x] Commit and push plugin, test, plan, README

## Verification

- `python3 -m unittest tests.test_session_concurrency_limit -v`
- `node --input-type=module -e 'import p from "<plugin>"; ...'` shape check
- Live: `opencode service status`, log line `session-concurrency-limit:`
- `opencode api get /api/info` 200 after load
