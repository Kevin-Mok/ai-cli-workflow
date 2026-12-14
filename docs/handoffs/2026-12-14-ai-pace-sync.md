# Handoff: ai-pace backend, merged output, caveman, background sync (2026-12-14)

## Task
- Keep human `ai-pace` output merged: `Lane | Best for | Use now | Left | Resets | Pace | Status`.
- Categories: Editor (OpenCode), Planning (Claude), Vision (Z.ai), Overflow (Zen Free + OpenCode Go).
- Usable rows first by pace; labeled `Back off — throttled` divider; throttled rows last (OpenCode Go bottom).
- Resets spaced relative (`in 2d 2h`); Pace words `slow` / `on pace` / `3x fast`; Left green >=50, yellow 20-49, red <20.
- Machine backend: `--json`, `--context`, `--for <harness>`, `--model <role>`, `--command <role>`, `--apply`, `--history`, `--revert`, `--sync-if-due`.
- Caveman terse output rule all harnesses including Plan mode; installed `~/.agents/skills/caveman` + `~/.claude/skills/caveman` symlink; context block carries rule.
- systemd user timer `ai-pace-sync.timer` every 5 min; no shell startup hook.
- All handoffs tracked in repo `docs/handoffs/` and committed.

## Done
- Rewrote `dot_local/bin/executable_ai-pace` (schema v2, roles, context, harness adapters, apply/history/revert, auto-sync hysteresis, lockfile, 4-min freshness).
- Installed script to `~/.local/bin/ai-pace`.
- `dot_local/bin/executable_fm-model-router` synced to state (previous step).
- Added `dot_config/systemd/user/ai-pace-sync.{service,timer}`, installed/enabled user timer.
- Installed caveman skill copies for agents/claude; lc AGENTS already has terse caveman rule; `--context` emits explicit caveman rule incl Plan mode.
- Added `cli-output` skill earlier in this thread (`dot_agents/skills/cli-output`, admission PASS, tests pass).
- Lessons logged in `tasks/lessons.md`; policy preference in `feedback.log`.

## Continuation (2026-12-14)
- Verified timer fired 13:25:21/13:30 and state/context refreshed; `--details` and all `--for` adapters tested.
- Fixed `--apply`/`--revert`: backup batches now keep one manifest per apply with unique per-path backups; revert restores latest batch (tested on disposable temp HOME incl. CLAUDE.md managed block). Preview now prints proposed model/effort values; history records real old values.
- Fixed `--for fish` quoting (`shlex.quote`, verified via `ai-pace --for fish | source`), context literal `%%`, and overflow free-tier routing for burn >2.8%/day (roles, opencode, codex adapters aligned).
- Verified auto-sync hysteresis with temp HOME + fixture quota: pending knobs apply, backups revert, fresh state skips refresh.
- Left `.harness/public-history-sanitization` untouched as legacy Oct task.
- Updated `references/delivery.md` conversation handoff section with `context-handoff` and `docs/handoffs/` convention.
- Installed copy synced to `~/.local/bin/ai-pace`; full `refresh-config` skipped to avoid importing unrelated dirty managed files (per-path copy precedent). No live config `--apply` run; temp HOME only.
- Open: none on this handoff. Unrelated dirty repo files remain untouched.
- Schema v3: `warnings` entries are `{text, sub}` objects; rendering drops the fake Zen lane/footer, shows model ids only, pins throttle order, and aligns emoji prefixes.
- Display checks: `python3 -m unittest tests.test_ai_pace_lanes -v` passes 7 tests; `ai-pace`/`--plain`/`--context` show no cursor or Zen rows and one aligned Critical action. Shipped `11ef1fa..12e4831`.

## Verification commands
```
ai-pace && ai-pace --plain && ai-pace --details | head -25
ai-pace --json | jq -e '.roles and .lanes' && ai-pace --for opencode | jq -e .model
~/.local/bin/fm-model-router text && ~/.local/bin/fm-model-router vision
systemctl --user status ai-pace-sync.timer --no-pager
```

## Resume prompt
Use context-handoff: read docs/handoffs/2026-12-14-ai-pace-sync.md, inspect artifacts, continue next action, update this file.

## Recommended runner
OpenCode with `opencode-go/deepseek-v4.1-flash` (`oc`) for implementation; use `zai-coding-plan/glm-5.4 --variant low` off-peak only for bounded slices; Claude Opus `-p` only for planning review before 15:00 Toronto.
