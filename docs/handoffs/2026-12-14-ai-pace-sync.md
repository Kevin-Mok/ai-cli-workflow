# Handoff: ai-pace backend, merged output, caveman, background sync (2026-12-14)

## Task
- Keep human `ai-pace` output merged: `Lane | Best for | Use now | Left | Resets | Pace | Status`.
- Categories: Editor (Cursor), Planning (Claude), Vision (Z.ai), Overflow (Zen Free + OpenCode Go).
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

## Open / next action
- Verify timer fires and state mtime updates; verify `--apply` preview/diff and `--revert` with a disposable temp copy before relying on auto knob switch.
- Test all `--for` adapters and `--details`; decide whether `.harness/public-history-sanitization` stays as legacy.
- Possibly update `references/delivery.md` conversation handoff section to name `context-handoff` and `docs/handoffs/` convention.
- Commit/push handoff + code changes (stage only intended paths; repo has unrelated dirty files).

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
