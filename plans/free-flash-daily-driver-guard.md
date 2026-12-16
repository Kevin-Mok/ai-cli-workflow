# Free Flash daily driver and zero-cost guard

## Purpose and outcome

Make free DeepSeek V4.1 Flash the default OpenCode daily driver while keeping paid OpenCode Go Flash as the fallback. `ai-pace` detects when the free model disappears or stops being zero-cost and automatically routes editor, overflow, roles, adapters, desired OpenCode knobs, and context back to paid Go Flash.

## Current context and scope

- Relevant files: `dot_local/bin/executable_ai-pace`, `dot_local/bin/ai_pace_benchmark.py`, `dot_local/bin/executable_fm-model-router`, `dot_config/opencode/private_opencode.json`, `dot_config/fish/config.fish.tmpl`, `dot_claude/CLAUDE.md.tmpl`, `tests/test_ai_pace_lanes.py`, `docs/smoke-tests.md`, `README.md`, `docs/zai-coding-plan.md`, `docs/firstmate.md`.
- Assumption: free and paid Flash share the same model family; paid Go keeps native quota and larger-context fallback value.
- Protected dirty state: unrelated privacy-gate, statusline, prompt, postmortem, and plan changes remain untouched. The pre-existing deletion of `dot_config/opencode/opencode.json` and untracked `dot_config/opencode/private_opencode.json` are not implicitly staged or bundled.
- Non-goals: no paid subscription cancellation, no automatic model-cost billing beyond catalog price checks, no commit or push in this pass.

## Decisions

- Default route: `opencode/deepseek-v4.1-flash-free`; paid fallback: `opencode-go/deepseek-v4.1-flash`.
- Guard input: live `https://opencode.ai/zen/v1/models` catalog entry must exist with zero input, output, and cache prices.
- Guard state: six-hour cache TTL; malformed or missing cost metadata is not free; no cache plus failed probe fails closed to paid Go Flash.
- Overrides: `AI_PACE_FREE_FLASH=off|on`; `ai-pace --at` uses `read_only=True` and writes no cache.
- Router retry: only retry when the fallback differs from the primary model; otherwise return the primary failure.
- Free pool accounting and launch/mid-session routing: see plans/free-flash-pool-routing.md.

## Checklist

- [x] Add failing tests for free-first routing, guard fallback/overrides, catalog parsing, cache/probe fail-closed behavior, price-change reversion, read-only `--at`, OpenCode defaults, and router retry behavior.
- [x] Implement guard and routing fallback in `executable_ai-pace`.
- [x] Update OpenCode config source, benchmark advice, router explanation/retry, Fish comments, Claude template, smoke tests, README, and related docs.
- [x] Apply managed config changes with `refresh-config` and verify live files match sources.
- [x] Run focused and related regression suites, syntax checks, diff checks, and live guard checks.

## Verification evidence

- RED: new `test_only_retries_when_fallback_differs_from_primary` failed with return code `0 != 7` before router fix; guard tests observed failing before implementation.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes tests.test_check_fish_abbr tests.test_fish_alias tests.test_reserved_fish_shortcut tests.test_zai_quota tests.test_zai_plan_doctor tests.test_opencode_statusline_quota` -> 106 tests OK.
- `python3 -m py_compile ...`, `bash -n dot_local/bin/executable_fm-model-router`, and `git diff --check` on task files -> exit 0.
- Live `ai-pace --json` -> `.free_flash.enabled == true`, editor and overflow are free Flash.
- Live `AI_PACE_FREE_FLASH=off ai-pace --json` -> `.free_flash.enabled == false`, editor and overflow are paid Go Flash.
- Live `~/.config/opencode/opencode.json` matches `dot_config/opencode/private_opencode.json`; model, small_model, general, and explore use free Flash.
- Live `~/.local/bin/ai-pace` matches repo source.

## Risks and rollback

- Catalog may omit cost metadata or change format; guard fails closed to paid Go Flash.
- Cached zero-cost status may persist up to six hours after a price change.
- Rollback: set `AI_PACE_FREE_FLASH=off`, revert the listed files, and rerun `refresh-config`.
