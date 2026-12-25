# bmoi: the watch service health command ran as a broken command array

Living incident, recorded December 24, 2026, then resolved the same evening.

## Symptom

`systemd-service.py install --name bmoi-watch` exited 3 with the service in `activating / auto-restart`, PID 0. The journal showed the wrapper exiting 1. The generated health probe was `health_cmd=('f=$HOME/.local/state/bmoi/watch.heartbeat;' '[' '-f' '$f' ']' ...)`, which runs `f=...;` as a command name.

A second fault had hidden behind the first: the installed `bmoi` was built before `bmoi watch` existed, so the wrapper passed `watch` as a PATH argument and bmoi exited 1 with `not in the sync list`.

## Impact

No live file changed. The watcher restarted every grace window. To stop restarts landing mid-sync, the health timer was stopped and disabled until the probe was fixed.

## Evidence

- `journalctl --user -u bmoi-watch.service`: `failed watch: not in the sync list`, exit 1, then "Scheduled restart".
- The generated `~/.local/share/systemd-service/bmoi-watch-healthcheck.sh` showed the split array; `systemd-service.py test --health-cmd '<shell string>'` rejected it with `missing command`.
- After `build-bmoi`, the wrapper's `bmoi watch --plain` ran and the heartbeat appeared.

## Lookup record

- The `systemd-service` skill states that the probe is a command, and that a versioned probe belongs in `scripts/executable_<name>-healthcheck`; nothing in it covers `;` in `--health-cmd`. No stored fix matched.
- Decision: one tracked probe script as the health command.

## Cause

The tool splits `--health-cmd` with `shlex` into command plus arguments, then runs the first element as the executable. A shell string containing `;`, `&&` or `$(( ))` therefore cannot work. The unit comment also recorded that broken string, so a later `install --unit` without `--health-cmd` would have armed it again.

## Remedy

- Added `scripts/executable_bmoi-watch-healthcheck`: exit 0 when the heartbeat is 60 seconds or younger, 1 otherwise. Its path is the recorded health command.
- Unit comment now records that path.
- `build-bmoi` installed the current program before the service start.
- Reinstalled with `--health-cmd /home/kevin/scripts/bmoi-watch-healthcheck --health-interval 30`.

## Verification

- `systemd-service.py test --name bmoi-watch`: every row PASS, including crash restart, no crash loop, health after restart, `systemctl` restart, enabled, linger, health timer armed and health command passed.
- The health check service runs and finishes; a healthy unit is not restarted.
- Live probes: repo to live 0.44 s, live to repo 1.37 s, both edited keeps live, branch switch changes nothing live, ten quick saves end matching.
- Idle CPU 0.74% over 60 s; heartbeat age 1 s.

## Limits

Any future health command must be one executable with plain arguments. A shell string will fail closed, which restarts the unit; the grace window hides it for a minute.
