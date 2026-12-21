# Jarvis bridge resilience (auto-recovery)

## Goal

Close the two liveness gaps in `jarvis-bridge.service`: a clean exit stays dead, and
a hung process (active unit, no live Discord gateway) is never restarted. Keep
intentional `jarvis stop` respected.

## Scope

1. **Unit hardening** — `dot_config/systemd/user/jarvis-bridge.service`:
   `Restart=always`, `RestartSec=10`, `StartLimitIntervalSec=0` (never give up).
2. **Heartbeat** — `dot_local/share/jarvis/bridge.ts` writes
   `~/.local/state/jarvis/bridge-heartbeat.json` (0600, every 30 s) with
   `pid`, `updated_at`, `gateway_status`, `ping_ms`; exposed as
   `writeBridgeHeartbeat()` for unit tests.
3. **Watchdog CLI** — `jarvis watchdog [--dry-run] [--plain]` in
   `dot_local/bin/executable_jarvis`: starts the bridge when it is down, restarts
   it when the heartbeat is missing, stale (> 150 s), from a different PID, or
   the gateway stays non-READY for 2 consecutive runs. Posts a restarted line to
   the `#health` webhook.
4. **Hold marker** — `jarvis stop` writes `~/.local/state/jarvis/watchdog-hold`;
   `jarvis start`/`jarvis restart` remove it; the watchdog skips while it exists.
5. **Watchdog timer** — new `jarvis-watchdog.service` + `jarvis-watchdog.timer`
   (2 min cadence, `OnBootSec=3min`), installed by
   `scripts/executable_setup-jarvis-systemd`.
6. **Doctor** — add a report-only `heartbeat` row.
7. **Docs** — `docs/jarvis.md` (CLI, units, state files), `docs/smoke-tests.md`
   check entry.

## Assumptions / decisions

- Readiness = discord.js `client.ws.status === 0` (READY); `ping < 0` means no
  measurement yet, so `ping_ms` stays informational only.
- Staleness window 150 s = 5 missed 30 s beats, so one slow event-loop tick or
  a decoupled timer is not a restart.
- Startup grace 180 s (process uptime) prevents restart loops during a slow
  login or command sync.
- `StartLimitIntervalSec=0` trades crash-loop CPU risk for never-again-failed;
  `RestartSec=10` keeps the loop slow.

## Verification

- [x] RED first: heartbeat unit test fails before `writeBridgeHeartbeat` exists
- [x] `cd dot_local/share/jarvis && bun test` green (286 pass, 1 skip)
- [x] `systemd-analyze --user verify` both unit files (exit 0)
- [x] `bash -n dot_local/bin/executable_jarvis scripts/executable_setup-jarvis-systemd`
- [x] `jarvis doctor --plain` shows service OK and heartbeat OK on live system (21/21)
- [x] `jarvis watchdog --dry-run --plain` reports healthy without restarting
- [x] kill -TERM bridge -> systemd restarted it within 10s (`NRestarts=1`)
- [x] scoped `chezmoi apply` + `./scripts/executable_setup-jarvis-systemd`; timer
      enabled, active, next run within 2 min
- [x] stale-heartbeat path restarted the unit (`restarted heartbeat stale 4519s`)
- [x] hold path: `jarvis stop` wrote marker, watchdog printed `skipped`, `jarvis start` cleared it
- [x] `bash tests/scripts/executable_jarvis_test.sh` and
      `tests/scripts/executable_setup-jarvis-systemd_test.sh` pass

## Outcome

Follow-up found during live verification: the timer's first firing landed while
the setup script was restarting the unit, so the watchdog saw `deactivating` and
started the unit plus posted a spurious `#health` line. Fixed by skipping
transient systemd states (`activating`, `deactivating`, `reloading`,
`refreshing`) with a repo test in `tests/scripts/executable_jarvis_test.sh`;
doctor health fixtures now seed a fresh heartbeat file.

## Risks

- Restart storms when Discord is unreachable: mitigated by 10 s `RestartSec`,
  but a bridge that exits instantly will loop every 10 s. Log check:
  `journalctl --user -u jarvis-bridge.service | grep -c "Started"`.
- Watchdog false positive if bridge legitimately runs without a gateway (tests
  only; never in the service).
