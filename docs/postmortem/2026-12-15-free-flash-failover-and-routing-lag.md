# Free Flash failover missed quota failure and routing lagged behind fresh state

- Date: 2026-12-15
- Status: verified_fix (2026-12-15)
- Root-cause confidence: confirmed
- Component: `dot_config/opencode/plugins/free-flash-failover.js`, `dot_local/bin/executable_ai-pace`
- Scope: free Flash exhaustion in top-level OpenCode sessions, 5-min routing sync, and Quota table pacing display

## Symptom

When the free DeepSeek Flash pool emptied at 2026-12-16T03:18:35Z,
`ai-pace` correctly reported `OpenCode Free ... empty ... Exhausted` and
notices said `Free Flash pool empty ... using paid Go Flash`, but:

1. The live top-level OpenCode session stayed on the failed free model instead
   of switching to paid OpenCode Go Flash and continuing.
2. The live `~/.config/opencode/opencode.json` stayed on free Flash until
   03:25:04Z even though the 5-min `ai-pace-sync.timer` ran at 03:20 and
   03:23 UTC.
3. The Quota table's OpenCode Free row showed only total 24h tokens, not the
   24h pacing estimate/buffer token context.

## Evidence

- Live `ai-pace --plain` at 03:25Z showed `OpenCode Free` `Use now = -`,
  `Left = empty`, `Pace = 26.8M tok/24h`, `Status = Exhausted`.
- Routing state at 03:25:03Z had `free_flash.enabled=false`, `source=quota`,
  `free_pool.status=EXHAUSTED`, `track=BUFFER`,
  `limit_estimate.tokens_24h=26774178`, `remaining_tokens=0`,
  `last_hit_iso=2026-12-16T03:18:35.135000+00:00`.
- OpenCode event probe with an explicitly free-model session emitted
  `session.step.failed` and `session.execution.failed`, but never
  `session.idle`. The plugin subscribed only to `session.idle`.
- `sync_if_due` returned when routing-state age was under 240s before calling
  `route_opencode`; render had written state at 03:20:05Z and the timer at
  03:20:14Z skipped routing.
- No failover API `cli starting` entries and no `free-flash-failover:` log
  lines appeared around the 03:18:35Z failure. Plugin load was active.

## Lookup record

- Query: `free Flash failover plugin session.idle quota exhausted routing stale`
  and `ai-pace OpenCode Free route sync_if_due`.
- Result: blocked by unrelated ledger consistency error
  (`local-pipewire-stream-server-mute` missing reciprocal links); no applicable
  prior incident retrieved. Fresh reproducers used below.

## Cause

- The failover plugin listened only for `session.idle`, while OpenCode quota
  failure ends with `session.execution.failed` (and `session.step.failed`).
- `sync_if_due` treated fresh routing state as a reason to skip routing itself,
  not just the expensive quota refresh, delaying route convergence.
- The table's free-pool pace cell omitted the limit estimate used by the 24h
  track and buffer guard.

## Remedy

- Subscribe `free-flash-failover.js` to `session.execution.failed` and
  `session.idle`; log setup, subscription, lookup/API failures and stderr;
  release dedupe on failed model switch. Keep subagent skip, cooldown, handled
  set, and route-last ordering.
- In `sync_if_due`, keep skipping `refresh_quota` for fresh state but run
  `route_opencode` using cached `free_flash` state.
- Show `used/limit` pacing tokens in the OpenCode Free table row under a clear
  `Pace tok/24h` column, retaining total tokens when no estimate exists.
- Add failing-first regressions in `tests/test_free_flash_failover.py` and
  `tests/test_ai_pace_lanes.py`.

## Verification

- RED: 5 targeted failures (plugin subscription/event/logging, fresh-state
  sync route, table pacing tokens); GREEN: `python3 -m unittest
  tests.test_free_flash_failover tests.test_ai_pace_lanes` -> 61 tests OK.
- `node --check`, `python3 -m py_compile`, and `git diff --check` passed.
- Deployed live via targeted `chezmoi apply` for `ai-pace` and the plugin;
  server watcher loaded the updated plugin at 03:29:50Z and `/api/plugin`
  reports `free-flash-failover` active with server feature.
- Live `ai-pace --plain` shows `OpenCode Free ... 26.8M/26.8M ... Exhausted`
  under `Pace tok/24h`; no line exceeds 120 columns; live route remains paid Go
  while free pool is exhausted.

## Remaining limits

- The failover event path was verified by the node integration harness (fake
  `HOME` binaries exercising setup, event event handling, API calls, prompt,
  route, and failure logging), not by forcing another live quota-failing
  session after deployment.
- Error matching remains a heuristic over provider quota error text; sessions
  created with `--standalone` are outside the service plugin path.
- `postmortem-memory` targeted check remains blocked by the pre-existing
  unrelated ledger mismatch (`local-pipewire-stream-server-mute`); the new
  report/finding entry needs that ledger repair before the helper can pass.
