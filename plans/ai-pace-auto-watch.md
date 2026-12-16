# ai-pace Auto-Watch ExecPlan

**Goal:** Make the interactive `ai-pace` dashboard refresh like `watch`, so one `ai` invocation keeps usage rates current until Ctrl-C.

## Purpose And Observable Outcome

- `ai-pace` and its `ai` shortcut auto-refresh every 5 seconds when stdout is a terminal; `--once` prints one snapshot.
- `ai-pace --watch [SECONDS]` forces live updates with a custom interval, including when piped; `--watch` uses 5 seconds.
- Terminal watch mode uses the alternate screen, clears each frame, shows a refresh/Ctrl-C footer, retries transient refresh errors, and restores the terminal on Ctrl-C.
- Non-TTY dashboard output and all machine/action flags remain one-shot. Per-frame refresh still writes routing state and context as before.

## Current Context And Scope

- Source: `dot_local/bin/executable_ai-pace` owns CLI parsing, quota refresh, and dashboard rendering. Live `~/.local/bin/ai-pace` byte-matches source at baseline (`82b84ca...`).
- Tests: `tests/test_ai_pace_lanes.py` uses `runpy` on the source script and unittest mocks.
- Docs: `README.md` AI routing paragraph and `docs/smoke-tests.md` ai-pace section. `docs/task-status.md` records delivery milestones.
- Protected dirty state: many unrelated modified/untracked files exist, including README, smoke-tests, aliases, scripts and prompts. Preserve every unrelated hunk; stage only task hunks.

## Assumptions And Decisions

- Default interval is 5 seconds because a quota probe takes about 1.4 seconds and frequent 2-second polling would hammer the provider.
- Auto-watch applies only to the plain dashboard when stdout is a TTY and `--at` is not set. `--once` suppresses it in a terminal.
- Explicit `--watch` with JSON/action flags is rejected; `--watch` and `--once` are mutually exclusive.
- Errors during a watch frame print a retry line and continue; one-shot errors keep their existing stderr text and nonzero exit.
- Ctrl-C exits 130 after restoring the alternate screen.
- Full `refresh-config` may be unsafe with unrelated dirty managed sources; use the established scoped per-path deployment if needed and verify live/source hashes.

## Ordered Checklist

- [x] Add RED unittest coverage for frame refresh/clear/alt-screen restore, error retry, 5-second default, explicit interval, `--once`, and non-TTY one-shot behavior.
- [x] Run focused tests and confirm expected missing-feature failures.
- [x] Implement `--watch [SECONDS]`, `--once`, TTY auto-watch, and watch loop in `dot_local/bin/executable_ai-pace`; update module usage text.
- [x] Run focused tests to GREEN, compile check, and relevant broader regression checks.
- [x] Update README, docs/smoke-tests, task status, and plan evidence.
- [x] Deploy reviewed live `ai-pace`, verify hash and interactive watch behavior with a PTY/timeout.
- [ ] Stage task-only hunks, run privacy/whitespace checks, commit and push if eligible under delivery rules; otherwise report exact residual state.

## Risks, Edge Cases, Rollback

- Terminal left in alternate screen if Ctrl-C occurs during refresh: `finally` always writes the restore sequence; test covers copy of alternative state.
- Refresh failure must not kill watcher; retry is verified by test.
- Non-TTY scripts must not hang: auto-watch checks `sys.stdout.isatty()`; `--once` and `--at` stay finite.
- Rollback: remove watch helpers/args and docs lines, restore source from prior commit, copy to live `~/.local/bin/ai-pace` (or scoped chezmoi apply), rerun tests.

## Verification

- RED then GREEN: `python3 -m unittest tests.test_ai_pace_lanes -v`.
- Regression: focused watch tests plus full `tests.test_ai_pace_lanes`, `python3 -m py_compile dot_local/bin/executable_ai-pace`, `git diff --check`.
- Manual PTY: run `ai-pace --plain --once`, then `ai-pace --plain --watch 1` under a timeout/PTY and verify at least two timestamp/title refreshes, footer, and clean Ctrl-C exit; verify `ai-pace --plain` non-TTY exits once.
- Deployment: `~/.local/bin/ai-pace` SHA-256 equals source; installed `ai` shortcut remains `ai-pace`.

## Progress And Evidence

- Baseline: source/live ai-pace SHA-256 match `82b84ca67c1e000001529cb949210804fd2c1b919f96151d88db35c59da25bcd`; user-requested feature not yet implemented.
- RED: `python3 -m unittest tests.test_ai_pace_lanes.AiPaceWatchTest -v` failed 5 new cases (missing `watch_dashboard`, unrecognized `--watch`/`--once`, no auto-watch call) and passed the invalid-argument case only because flags were unknown.
- GREEN: same command passed all 6 watch cases after implementation, exit 0.
- Regression: `python3 -m unittest tests.test_ai_pace_lanes -v` ran 72 tests; 71 passed including all watch/lane/router tests, with one pre-existing unrelated error (`test_opencode_config_defaults_to_free_flash` reads deleted `dot_config/opencode/private_opencode.json` already absent at baseline). `python3 -m py_compile dot_local/bin/executable_ai-pace` and `git diff --check` passed.
- Deployment: `chezmoi apply ~/.local/bin/ai-pace` succeeded; source and live SHA-256 both `1627acb213fde43107debfdf03ed75d93d9485de267e66158fbbcd7add8123dd`.
- Live checks: `ai-pace --plain --once` printed 1 frame and exited 0; `ai-pace --plain | cat` printed 1 frame and exited 0; PTY `ai-pace --plain` rendered 2 frames about 5 seconds apart, showed the refresh/Ctrl-C footer, entered and restored alternate screen (`?1049h`/`?1049l`) once each, and Ctrl-C exited 130 cleanly. `--watch 1 --plain` rendered 2 frames with 1s footer under a 5s timeout. `--watch --once` and `--watch 0` exited 2 with usage errors.
- Full `refresh-config` skipped to avoid touching unrelated dirty managed files; scoped exact chezmoi target applied. Live `ai` shortcut was already configured to `ai-pace` in prior milestone.
