---
name: systemd-service
description: Use when creating, installing, hardening, testing or reviving a long-running service or daemon on this machine — bot, API, watcher, tunnel, agent loop — with systemd units that must survive crashes, logout and reboot and keep passing a health probe.
---

# Systemd Service

A service is live only when it comes back from four deaths: a crash, a logout,
a reboot, and a hang. A unit that starts once proves none of them. Write the
unit, install it without a crash-looping ExecStart, then kill the process,
break its health probe, and read the proof.

## Procedure

1. Generate the hardened unit (user scope, no root needed):

   ```bash
   python3 ~/linux-config/dot_agents/skills/systemd-service/scripts/systemd-service.py \
     new --name bot --exec "~/code/bot/run.sh" \
     --health-cmd "curl -fsS http://127.0.0.1:8080/health" \
     --health-interval 60 --environment-file ~/.config/bot.env
   ```

   Use `--out dot_config/systemd/user/bot.service` when the service belongs to
   this repo (see Repo convention), `--scope system --run-as <user>` for a
   system-wide unit, `--watchdog-sec 60` instead of `--health-interval` when the
   app calls `sd_notify`, `--dry-run` to preview, `--json`/`--plain` for output.

2. Install it: `... install --name bot`. It preflights the unit first — a
   missing ExecStart binary, a nonexistent `WorkingDirectory` or a missing
   `EnvironmentFile` stops the install with exit 3 instead of leaving systemd to
   crash-loop forever. Then it writes the unit, runs `systemd-analyze verify`,
   `daemon-reload`, `enable`, `loginctl enable-linger` (user scope), starts it,
   and arms the health timer if `--health-interval` was given.

3. Prove it: `... test --name bot`. It SIGKILLs the main PID, waits for a new
   PID, checks `NRestarts` did not explode (crash loop), waits for the health
   probe to pass after the restart, watches for a few seconds to confirm the
   unit stays up, restarts through `systemctl`, and checks `UnitFileState`,
   `Linger` and the health timer. Exit 3 means not live; fix before claiming it.

4. Prove the hang path once by hand: make the app unhealthy without killing it
   (stop its dependency, close its upstream, send it a bad payload), watch the
   health timer restart it, and confirm the probe passes again. That is the only
   check a crash test cannot make.

5. Report the passing rows as evidence, not as a claim. Quote the rows from
   `test` plus `systemctl --user is-enabled bot.service` and
   `loginctl show-user "$USER" -p Linger`. Reboot persistence is those two
   facts; nothing else proves it without a reboot.

6. Inspect or debug later with `... status --name bot` (PID, restarts, enabled,
   linger, health timer, watchdog, journal warnings since the current start) and
   `journalctl --user -u bot.service -f`.

## Why the unit looks like that

| Line | Reason |
| --- | --- |
| `Restart=always` | A crash and a clean exit both come back; `on-failure` leaves a service that exits 0 dead. |
| `StartLimitIntervalSec=0` | Without it systemd gives up after 5 failures in 10s and leaves the unit failed, not restarting. |
| `After=network-online.target` | A bot or API that starts before DNS/network exits immediately and burns restarts. |
| `Environment=PATH=...` | systemd runs with a minimal PATH; a script calling `bun`, `opencode` or `~/.local/bin` tools fails without this. |
| `EnvironmentFile=` | Secrets stay in a 0600 file. Unit files are world-readable, so the install warns when the env file is not. |
| `WantedBy=default.target` | The enable symlink that makes it start at login (user scope) or boot (system). |
| linger | Without it the user manager stops at logout, so the unit is "enabled" and still not running. |
| health timer | `Restart=` only reacts to exits; a hung process that keeps the PID alive never restarts. |

## Health that is enforced, not just checked

`--health-interval N` writes three things: a probe script under
`~/.local/share/systemd-service/<name>-healthcheck.sh`, a oneshot
`<name>-healthcheck.service`, and a `<name>-healthcheck.timer` that runs it
every N seconds (user scope only; for system scope the script lives in
`/usr/local/lib`).

- The script runs the probe, and on failure `systemctl restart`s the unit. It
  exits 0 when the recovery was issued, so the check unit stays green instead of
  showing as `failed` in `systemctl --failed`; it exits 1 only when the restart
  itself failed.
- It skips while the unit is inside a `2 × interval` startup grace window
  (`ActiveEnterTimestampMonotonic` against `/proc/uptime`). Without that, every
  slow boot looks like a hang and gets restarted before it can ever be healthy.
  Pick an interval at least half the app's real startup time.
- The probe must be cheap and side-effect free: `curl -fsS` on a `/health`
  route, `pg_isready`, `redis-cli ping`, not a write or a paid API call.
- `--watchdog-sec N` is the alternative for apps you control: `Type=notify` plus
  `WatchdogSec` restarts a frozen process, but only if the app calls
  `sd_notify(WATCHDOG=1)` on schedule. The timer needs no app changes and is the
  default choice; do not use both.

## Traps

- `ExecStart` is not a shell: no pipes, redirects, `$VAR`, `&&`, wildcards or
  `~` expansion beyond a leading `~/`. Wrap the real command in a script under
  `~/.local/bin` and point `ExecStart` at it.
- A unit whose ExecStart is missing or non-executable does not fail fast: with
  `StartLimitIntervalSec=0` it restarts forever and the install still "succeeds".
  The install preflight exists to make that impossible.
- `NRestarts` counts automatic restarts and resets on a manual `systemctl
  restart`; read it after a short settle delay, and never treat 0 as proof that
  the unit never crashed.
- `RestartSec` is real time: a crash takes `RestartSec` before the new PID exists.
  A wait window shorter than that reports a false "did not restart".
- `Restart` reacts to exits only. A process that hangs but stays alive stays
  broken unless a health timer (above) or `WatchdogSec` covers it.
- A failing health probe that restarts the unit every interval while the app is
  still broken is correct behaviour; watch the journal, not the timer, to see
  whether the app itself is failing.
- Timers that must run after sleep or reboot need `Persistent=true`. The
  generated health timer deliberately does not: a missed check must not trigger
  a burst of restarts at wake.
- `Type=oneshot` units have no `MainPID`; the crash test does not apply, use
  `RemainAfterExit=yes` plus the timer's `LastTriggerUSec` instead.
- Journal warnings from an earlier life of the unit look like current problems;
  `status` and `test` filter with `--since` the current start time.
- For `--scope system`, use absolute paths and `WantedBy=multi-user.target`,
  install with `sudo`, and expect `%h` not to resolve.

## Repo convention

Units owned by `~/linux-config` live as chezmoi sources in
`dot_config/systemd/user/<name>.service` and are installed by
`refresh-config`. Edit the repo file, never the live copy under
`~/.config/systemd/user/`, or the next apply overwrites the edit. A repo-managed
service that needs health enforcement records `--health-cmd` and
`--health-interval` in the source unit comments, and `install --unit` then writes
the companion `<name>-healthcheck.service`/`.timer` beside the live unit and the
probe script under `~/.local/share/systemd-service/`. If the probe itself must be
versioned, keep it as `scripts/executable_<name>-healthcheck` and point the check
unit's `ExecStart` at it. Follow the `executable_setup-jarvis-systemd` pattern
(`--check`, `--plain`, `systemd-analyze verify`) when a repo unit needs its own
installer or test under `tests/scripts/`.
