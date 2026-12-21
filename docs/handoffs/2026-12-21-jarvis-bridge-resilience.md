# Handoff: Jarvis bridge auto-recovery

Written 2026-12-21 13:00 EST in `linux-config`. State was true then; re-check
live state before acting.

## Launch this session

```fish
cd /home/kevin/linux-config && opencode -s ses_d6652378bffeYYC6CA9cu8Mfg4
```

Resume with a prompt:

```fish
cd /home/kevin/linux-config && opencode -s ses_d6652378bffeYYC6CA9cu8Mfg4 -p "Read docs/handoffs/2026-12-21-jarvis-bridge-resilience.md and continue from Ordered Next Actions."
```

## Goal and Done Criteria

Goal: make `jarvis-bridge.service` recover from clean exits, crashes, and hangs.
- DC1: unit uses `Restart=always`, `RestartSec=10`, `StartLimitIntervalSec=0`.
- DC2: bridge writes `bridge-heartbeat.json` (0600, 30s) with pid/timestamp/gateway state.
- DC3: `jarvis watchdog` starts/restarts a down or stale bridge; `jarvis stop` writes a hold marker the watchdog respects.
- DC4: `jarvis-watchdog.service` + `.timer` installed, enabled, firing every 2 min.
- DC5: `docs/jarvis.md`, `plans/jarvis-bridge-resilience.md`, smoke tests updated.
- DC6: live kill test increments `NRestarts`, `jarvis doctor --plain` shows heartbeat OK.

## Constraints

- Do not touch unrelated dirty files: `dot_local/bin/executable_ai-pace`, `plans/termux-mobile-ai-pace-discord-usage.md`, `tests/test_ai_pace_*.py`, untracked `docs/8tb-*`, `docs/command-code.md`, `docs/x-agentic-*`, `os`, `subprocess`, `sys`. `docs/smoke-tests.md` had pre-existing edits; keep them.
- Run `refresh-config` (`rf`) before claiming completion; push on every commit after fetch-rebase.
- Do not restart the live bridge or run `setup-jarvis-systemd` until DC4 actions are intended (they restart the bridge).

## Decisions

- Heartbeat staleness 150s (5 missed 30s beats) avoids one slow tick causing a restart.
- Startup grace 180s (`ps etimes` on MainPID) covers slow login/command sync.
- Gateway non-READY for 2 consecutive 2-min checks triggers restart; counter in `jarvis-watchdog.json`.
- `watchdog-hold` marker makes intentional `jarvis stop` stick; `start`/`restart` clear it.
- `StartLimitIntervalSec=0` + `RestartSec=10`: never give up, loop stays slow.

## Current State

- Branch `main`; implementation, live apply, and verification complete; commit/push status recorded in the final reply.
- Applied live with scoped `chezmoi apply` plus `./scripts/executable_setup-jarvis-systemd`: bridge `Restart=always`/`StartLimitIntervalSec=0`, watchdog units enabled, `jarvis-watchdog.timer` active every 2 min.
- `context-handoff` skill requires a Launch block (agent/harness, session id, working directory, literal resume command) above the eight headings; ledger costs refreshed (`plan` and `handoff-sa` ledger costs were already stale on main).
- Live checks passed: `jarvis doctor --plain` 21/21 with heartbeat OK; kill -TERM restarted with `NRestarts=1`; stale-heartbeat watchdog restart worked; `jarvis stop` hold marker skipped then cleared by `jarvis start`.
- Transient state fix: watchdog now skips `activating|deactivating|reloading|refreshing` (the timer's first firing during setup restart had posted a spurious `#health` line). `tests/scripts/executable_jarvis_test.sh` and `executable_setup-jarvis-systemd_test.sh` pass.
- All 286 tests pass (1 skip) in `dot_local/share/jarvis`; `bash -n` passed for both scripts; `systemd-analyze --user verify` passed on all three units.

## Evidence and Failed Attempts

- DC1 — met — `git diff dot_config/systemd/user/jarvis-bridge.service` → Restart=always etc. — file.
- DC2 — met — `bun test` (13 files, 286 pass) → includes 3 heartbeat tests — `dot_local/share/jarvis/bridge.test.ts`.
- DC3 — met (unit-level) — `bash -n dot_local/bin/executable_jarvis` → ok; live behavior unproven.
- DC4 — met — `systemctl --user list-timers jarvis-watchdog.timer` shows next run within 2 min and timer active.
- DC5 — met — `git diff docs/jarvis.md docs/smoke-tests.md plans/jarvis-bridge-resilience.md`.
- DC6 — met — kill -TERM test gave `NRestarts=1`, stale-heartbeat restart worked, `jarvis doctor --plain` 21/21 with `heartbeat updated 6s ago`.
- Failure: none in this session.

## Artifacts

- [plan](plans/jarvis-bridge-resilience.md): scope, assumptions, risks.
- [bridge.ts](dot_local/share/jarvis/bridge.ts): heartbeat constants/writer and 30s interval after login.
- [executable_jarvis](dot_local/bin/executable_jarvis): `watchdog`, hold markers, doctor heartbeat row.
- [setup script](scripts/executable_setup-jarvis-systemd): installs/enables bridge, watchdog, watchdog timer.
- [docs/jarvis.md](docs/jarvis.md): liveness section, CLI table, state files.

## Blockers

- None — verified by clean tests and verify commands.

## Ordered Next Actions

1. Owner: agent — Action: if changes are uncommitted, commit only the jarvis files + plan + handoff + `dot_agents/skills/context-handoff/` + `docs/skill-admissions.md` + `tests/scripts/executable_jarvis_test.sh`, then fetch-rebase-push — Expected: push succeeds, unrelated dirty files unchanged — Stop if: push is rejected or conflicts need manual merge.
2. Owner: agent — Action: `sleep 20; jarvis watchdog --dry-run --plain; jarvis doctor --plain` — Expected: `healthy` with heartbeat under 150s and `OK: all 21 check(s) passed` — Stop if: heartbeat stale or missing.
3. Owner: agent — Action: `systemctl --user list-timers jarvis-watchdog.timer --no-pager` — Expected: next run within 2 minutes after the heartbeat is older than 180s startup grace — Stop if: timer inactive.
