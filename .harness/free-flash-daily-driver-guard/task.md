# Task: Free Flash quota-first with paid OpenCode Go fallback

## Request

Amend `ai-pace` so OpenCode free DeepSeek V4.1 Flash quota is used whenever
available, then automatically switches to paid OpenCode Go quota as fallback
only after free quota is exhausted or unavailable.

## Constraints

- Free model: `opencode/deepseek-v4.1-flash-free`; paid fallback:
  `opencode-go/deepseek-v4.1-flash`. Their quotas are independent.
- Use free while available; paid Go is fallback only.
- Preserve unrelated dirty work in `/home/kevin/linux-config` and
  `/home/kevin/coding/firstmate`; do not revert, stage, overwrite, or bundle
  unrelated changes.
- Do not expose secrets, OAuth tokens, workspace IDs, or PII in logs/output.
- Keep `read_only`/`--at` behavior side-effect-free and cache semantics
  testable without dependence on the live user OpenCode DB.
- Follow repo AGENTS.md: TDD, decision-complete plan, docs in same change,
  commit/push only when authorized.

## Sources and evidence

- `plans/free-flash-daily-driver-guard.md`: existing plan; now incomplete for
  free-quota exhaustion accounting.
- `dot_local/bin/executable_ai-pace`: current uncommitted implementation.
- `tests/test_ai_pace_lanes.py`: current uncommitted tests; 4 failures.
- OpenCode session DB `~/.local/share/opencode/opencode.db` table
  `session_message` contains JSON error events with `error.type ==
  "provider.quota"`, message `"Free usage limit reached..."`, and
  `error.retryAfterMs`; later successful free messages can clear an earlier
  error. Live DB has no free-quota usage/reset endpoint beyond this signal.
- Local OpenCode API `/api/experimental/usage/limits` exposes only paid Go
  windows and budgets, not free quota.

## Deliverables / observable acceptance criteria

1. Free quota available -> free Flash remains editor/overflow/firstmate default.
2. Free quota exhausted -> detect via session DB + `retryAfterMs`, route to paid
   Go Flash, surface reason in context/render, resume free after retry window.
3. A later successful free Flash message clears earlier exhaustion.
4. Paid Go exhaustion does not disable free Flash; quotas accounted separately.
5. Free Flash limit metadata (`context`, `output`, `rate_limit: null`, promo)
   is exposed through `free_flash`, `zen_free`, render, details, and context.
6. Catalog guard cache/stale/probe-failed/env override/read-only tests pass and
   are isolated from live DB state.
7. Plan, docs, benchmark/router surfaces, and verification evidence updated;
   focused and related suites green.

## Current baseline

`python3 -m unittest tests.test_ai_pace_lanes`: 40 tests, 4 failures (see
`progress.md`). No commit/push performed.
