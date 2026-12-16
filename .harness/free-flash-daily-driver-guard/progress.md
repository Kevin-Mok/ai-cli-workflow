## Goal and Done Criteria
Goal: Free OpenCode Flash quota-first with automatic paid OpenCode Go fallback.
- DC1: Free quota available -> free Flash default.
- DC2: Free exhausted -> paid Go until server retry window, then resume free.
- DC3: Later successful free message clears exhaustion; paid Go exhaustion never blocks free.
- DC4: Limit metadata/render/context exposed (`200k ctx / 32k out`, no published rate cap, limited-time promo).
- DC5: Guard/cache/stale/probe-failed/override/read-only tests pass without live-DB leakage.
- DC6: Plan/docs updated; focused and related suites green.

## Constraints
- Preserve unrelated dirty work in `/home/kevin/linux-config` and `/home/kevin/coding/firstmate`; never revert, stage, overwrite, or bundle it.
- Do not expose secrets, tokens, workspace IDs, or PII.
- No commit/push unless authorized; follow repo TDD and plan-update rules.
- Keep `read_only`/`--at` side-effect-free; free and paid Go quotas stay independent.

## Decisions
- Free Flash is daily driver; paid Go is fallback only after free exhaustion/unavailability.
- Free exhaustion signal: read-only SQLite scan of `~/.local/share/opencode/opencode.db` `session_message` JSON for `provider.quota` / `FreeLimitGoActiveError` / `FreeUsageLimitError`, using `error.retryAfterMs`; later successful free message clears it.
- Local limits API exposes only paid Go windows/budgets; no free usage/reset endpoint found.
- Catalog cache covers zero-cost state only; quota checked fresh; tests must isolate DB path.
- Free pool lane, launch/timer routing (`--route-opencode`), fish wrapper, and failover plugin executed per `plans/free-flash-pool-routing.md`.

## Current State
- Branch `main`; uncommitted ai-pace work spans `executable_ai-pace`, `tests/test_ai_pace_lanes.py`, `ai_pace_benchmark.py`, `executable_fm-model-router`, new failover plugin/fish function/tests, docs, config; unrelated dirty files untouched.
- Slices 1-5 of `plans/free-flash-pool-routing.md` complete, checklist ticked, verification evidence filled.
- `python3 -m unittest tests.test_ai_pace_lanes`: 50 tests OK. Combined suites: 131 tests OK.
- `refresh-config` blocked by protected pre-existing `.claude/CLAUDE.md` template drift; targeted `chezmoi apply` installed `ai-pace`, plugin, and fish function. `opencode service restart` deferred because active TUI sessions are mid-task.

## Evidence and Failed Attempts
- DC1 — met — free-first route and free Flash default verified in tests and live JSON.
- DC2 — met — `test_free_quota_exhaustion_falls_back_to_paid_go_until_retry` passes; live pool EXHAUSTED routes editor/model/subagents to paid Go until retry window, then cache reset resumes free.
- DC3 — met — later successful free message clears exhaustion, parsed JSON finish handling; paid Go exhaustion independent in tests.
- DC4 — met — limit metadata, Quota table free lane, details, and context lines pass tests; `--plain` renders free pool line.
- DC5 — met — isolated temp DB, cache/stale/probe/override/read-only tests pass; `ai-pace --json | grep -c 'org_'` = 0.
- DC6 — met — plan/docs updated (README, smoke-tests, fm-model-router comment, daily-driver plan, pool-routing plan); 131 tests OK; `git diff --check` OK.
- Prior failures resolved: temp DB isolation, JSON finish parsing, cache reset source `"cache"`, quoted tool-output rows, spaced JSON handling.

## Artifacts
- [task.md](task.md): request, constraints, criteria, sources.
- [plan](../../plans/free-flash-daily-driver-guard.md): updated with free-pool routing pointer.
- [pool plan](../../plans/free-flash-pool-routing.md): completed and verified.
- [ai-pace](../../dot_local/bin/executable_ai-pace): implementation.
- [tests](../../tests/test_ai_pace_lanes.py): ai-pace tests.
- [failover tests](../../tests/test_free_flash_failover.py): plugin tests.

## Blockers
- `refresh-config` and `opencode service restart` require resolving protected local template drift / quiet TUI sessions; neither blocks code/test completion.

## Ordered Next Actions
1. Kevin reviews uncommitted changes and commits with `/cs`.
2. When no TUI session is mid-task, run `opencode service restart` to load the plugin.

Verdicts: 6 met / 0 open.
