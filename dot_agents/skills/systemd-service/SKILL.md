---
name: systemd-service
description: Use when creating, installing, hardening, testing or reviving a long-running service or daemon on this machine — bot, API, watcher, tunnel, agent loop — with systemd units that must stay alive through crashes, logout and reboot.
---

# Systemd Service

A service is live only when it comes back from three deaths: a crash, a logout,
and a reboot. A unit that starts once proves none of them. Write the unit,
install it, then kill the process and read the proof.

## Procedure

1. Generate the hardened unit (user scope, no root needed):

   ```bash
   python3 ~/linux-config/dot_agents/skills/systemd-service/scripts/systemd-service.py \
     new --name bot --exec "~/code/bot/run.sh" \
     --health-cmd "curl -fsS http://127.0.0.1:8080/health"
   ```

   Use `--out dot_config/systemd/user/bot.service` when the service belongs to
   this repo (see Repo convention), `--scope system --run-as <user>` for a
   system-wide unit, `--dry-run` to preview, `--json`/`--plain` for output.

2. Install it: `... install --name bot`. That writes the unit, runs
   `systemd-analyze verify`, `daemon-reload`, `enable`, `loginctl
   enable-linger` (user scope), then starts it and prints status.

3. Prove it: `... test --name bot`. It SIGKILLs the main PID and waits for a
   new PID, checks `NRestarts`, restarts through `systemctl`, checks
   `UnitFileState` and `Linger`, and runs `--health-cmd` if given. Exit 3 means
   not crash-safe; fix before calling it live.

4. Report the passing checks as evidence, not as a claim. Quote the rows from
   `test` plus `systemctl --user is-enabled bot.service` and
   `loginctl show-user "$USER" -p Linger`. Reboot persistence is these two
   facts; nothing else proves it without a reboot.

5. Inspect or debug later with `... status --name bot` (PID, restarts, enabled,
   linger, journal warnings) and `journalctl --user -u bot.service -f`.

## Why the unit looks like that

| Line | Reason |
| --- | --- |
| `Restart=always` | Both a crash and a clean exit come back; `on-failure` leaves a service that exits 0 dead. |
| `StartLimitIntervalSec=0` | Without it systemd gives up after 5 failures in 10s and leaves the unit failed, not restarting. |
| `After=network-online.target` | A bot or API that starts before DNS/network exits immediately and burns restarts. |
| `Environment=PATH=...` | systemd runs with a minimal PATH; a script calling `bun`, `opencode` or `~/.local/bin` tools fails without this. |
| `WantedBy=default.target` | The enable symlink that makes it start at login (user scope) or boot (system). |
| linger | Without it the user manager stops at logout, so the unit is "enabled" and still not running. |

## Traps

- `ExecStart` is not a shell: no pipes, redirects, `$VAR`, `&&`, wildcards or
  `~` expansion beyond a leading `~/`. Wrap the real command in a script under
  `~/.local/bin` and point `ExecStart` at it.
- Put secrets in `EnvironmentFile=%h/.config/<name>.env`, not `Environment=`;
  unit files are world-readable.
- `Restart` reacts to exits only. A process that hangs but stays alive stays
  broken: add `WatchdogSec` with `sd_notify` or a health-check timer (this repo
  uses the oneshot `jarvis-watchdog.timer` pattern).
- Timers that must run after sleep or reboot need `Persistent=true`.
- `Type=oneshot` units have no `MainPID`; the crash test does not apply, use
  `RemainAfterExit=yes` plus the timer's `LastTriggerUSec` instead.
- For `--scope system`, use absolute paths and `WantedBy=multi-user.target`,
  install with `sudo`, and expect `%h` not to resolve.

## Repo convention

Units owned by `~/linux-config` live as chezmoi sources in
`dot_config/systemd/user/<name>.service` and are installed by
`refresh-config`. Edit the repo file, never the live copy under
`~/.config/systemd/user/`, or the next apply overwrites the edit. Follow the
`executable_setup-jarvis-systemd` pattern (`--check`, `--plain`,
`systemd-analyze verify`) when a repo unit needs its own installer or test under
`tests/scripts/`.
