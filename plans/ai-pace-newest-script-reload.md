# ai-pace Newest Script Reload ExecPlan

**Goal:** A running `ai-pace` watch loop reloads the newest `ai-pace` script before each refresh, so edits and deployments take effect without restarting the dashboard.

## Scope And Decisions

- On every watch frame, check the running script, live `~/.local/bin/ai-pace`, and repo source `~/linux-config/dot_local/bin/executable_ai-pace`.
- Pick the candidate with the greatest mtime. If it is newer than the mtime recorded when this process started, restore the alternate screen and `os.execv` the newest script with the same arguments.
- A failed exec prints a reload warning and keeps the current dashboard alive.
- One-shot and machine modes keep current behavior; only watch mode reloads.
- No self-update/write occurs; the script only executes whichever existing copy is newest.

## Checklist

- [x] Add RED tests for script detection/reload and main wiring.
- [x] Implement reload check in `dot_local/bin/executable_ai-pace`.
- [x] Run focused and broader ai-pace tests, compile check, diff check.
- [x] Update README, smoke tests, plan evidence.
- [x] Deploy live script via scoped chezmoi apply and verify hashes.

## Evidence

- RED: `python3 -B -m unittest tests.test_ai_pace_lanes.AiPaceWatchTest -v` failed the four new reload/wiring cases for missing `reload_argv_if_newer`, unexpected `check_reload`, and unwired main callback.
- GREEN: same command passed all 10 `AiPaceWatchTest` cases, exit 0.
- Broader: `python3 -B -m unittest tests.test_ai_pace_lanes -v` ran 84 tests; 83 passed with the same pre-existing unrelated error (`test_opencode_config_defaults_to_go_flash` reads missing `dot_config/opencode/opencode.json`). `python3 -m py_compile dot_local/bin/executable_ai-pace` and `git diff --check` passed.
- Deployment: `chezmoi apply ~/.local/bin/ai-pace` succeeded. Source and live SHA-256 both `8a10188a9e286a2efc455ec5f77b229b9ba95794205ee5ad239f0e01aac9c8ed`.
- Live PTY check: `ai-pace --plain --watch 1` ran while live script mtime was bumped; output showed two frames, one alternate-screen restore and two enters, and no `Reload failed` line. Full `refresh-config` skipped to avoid touching unrelated dirty managed sources; scoped exact target applied.

## Verification

- `python3 -B -m unittest tests.test_ai_pace_lanes.AiPaceWatchTest -v`
- `python3 -B -m unittest tests.test_ai_pace_lanes -v`
- `python3 -m py_compile dot_local/bin/executable_ai-pace`
- `git diff --check`
- Live/source SHA-256 match after scoped apply.
