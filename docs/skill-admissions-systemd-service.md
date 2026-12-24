# `systemd-service` lifecycle skill — PASS (2026-12-23)

Explicit user request in `lc`: a systemd workflow that creates, installs and
tests a service so it goes live, stays healthy and stays alive through
deaths/restarts.

## First proof — crash, enable, linger (2026-12-23)

Throwaway user unit `svcskill-smoke` (`/usr/bin/sleep 900`): `install` enabled
it, linger was already on, `test` sent SIGKILL to pid 2408942 and the unit came
back as pid 2410376 (`NRestarts=1`), then a `systemctl restart` returned it
active with `UnitFileState=enabled`, `Linger=yes`. The unit and symlink were
removed afterwards.

## Health pass — hung-but-alive recovery (2026-12-23)

That first version could only prove a crash. A process that hangs keeps its PID,
so `Restart=always` never fires and the unit reads `active` while serving
nothing. The skill now takes four deaths: crash, logout, reboot and hang.

What changed:

- `--health-interval N` generates `<name>-healthcheck.sh` under
  `~/.local/share/systemd-service/`, a oneshot `<name>-healthcheck.service` and a
  `<name>-healthcheck.timer` that runs the probe every N seconds and
  `systemctl restart`s the unit on failure. The probe script skips checks inside
  a `2 × interval` startup grace window so a slow boot is not mistaken for a
  hang.
- `install` preflights the unit: a missing or non-executable `ExecStart`, a
  nonexistent `WorkingDirectory` or a missing `EnvironmentFile` fails with exit
  3 before anything is written. With `StartLimitIntervalSec=0`, a bad ExecStart
  would otherwise restart forever while the install still "succeeded".
- `test` now waits for the health probe after the crash restart, rejects a crash
  loop over `--stable-sec`, reports the crash restart evidence after a settle
  delay, and proves the health timer is armed. `status` reports the timer,
  disables stale journal noise with `--since` and gains `--watchdog-sec` for apps
  that call `sd_notify`.

Real evidence on this machine (throwaway unit `svcskill-smoke`, Python
`/health` server on 127.0.0.1:8099):

- `install` reported `installed`, `enabled`, `linger already enabled`, `active`,
  `healthcheck script`, `health service`, `health timer`, `health timer armed`.
- `test --health-wait 20 --stable-sec 3` printed all PASS: `restart after crash
  — new pid 3048371, restarts 1`, `no crash loop`, `healthy after restart —
  passed after 0s`, `stays up`, `restart via systemctl`, `UnitFileState=enabled`,
  `Linger=yes`, `health timer armed`, `health command — passed after 1s`.
- Hang path: touched the unhealthy flag while the process stayed alive (`/health`
  returned 500), the timer restarted the unit, the probe returned 200 again, and
  `<name>-healthcheck.service` ended `Result=success`, not `failed`.
- `tests/test_systemd_service_skill.py` went from 17 to 35 tests covering
  preflight refusal, timer/wrapper generation, wrapper restart on failure, health
  reuse and unhealthy reporting, restart-loop detection, watchdog units and
  health timer status.

Trap found by that proof: the first `test` run failed its final `health command`
check because the probe ran immediately after `systemctl restart`, before the app
bound its port. The check now polls up to `--health-wait`; the same failure also
showed `status` reporting journal warnings from the unit's previous life, which
now filters with `--since` the current start time.

Description 253 B, body 7483 B, cost 250.325, score 3.995 (value 4, uniqueness 2),
still above the admission cutoff. Closest survivors: `existing:tailscale-preview`
(reachable URL for a preview process, no unit lifecycle),
`existing:reusable-script` (script contract, not a service) and
`existing:smoke-test-capture` (manual checks, not boot/login persistence). None
owns unit generation, `Restart=always` with `StartLimitIntervalSec=0`, linger,
health enforcement or a crash/hang proof.

Repo-owned units keep their chezmoi source under `dot_config/systemd/user/`;
manual verification lives in `docs/smoke-tests.md` under "Install and prove a
systemd service".
