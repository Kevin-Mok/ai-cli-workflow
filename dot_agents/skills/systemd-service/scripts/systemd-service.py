#!/usr/bin/env python3
"""Create, install, prove and inspect a systemd service that stays up and healthy.

A service is only "live" when it comes back after a crash, after a logout and
after a reboot, and is still answering its health probe after that comeback.
This script writes the unit, refuses to install a unit whose ExecStart does not
exist, installs it with linger and boot enablement, optionally generates a
health-check timer that restarts the unit when the probe fails, then kills the
process to prove `Restart=always` works and that it is healthy again afterwards.

Usage:
  systemd-service.py new --name bot --exec "~/code/bot/run.sh" \\
      --health-cmd "curl -fsS http://127.0.0.1:8080/health" --health-interval 60
  systemd-service.py new --name bot --exec "~/code/bot/run.sh" \\
      --out dot_config/systemd/user/bot.service     # repo-managed source
  systemd-service.py install --name bot
  systemd-service.py test --name bot        # kill -9, prove restart and health
  systemd-service.py status --name bot

Defaults: --scope user (installs to $XDG_CONFIG_HOME/systemd/user and enables
linger), --restart-sec 10, --health-interval 0 (off), PATH=%h/.local/bin:
%h/.bun/bin:%h/.opencode/bin:/usr/local/bin:/usr/bin:/bin.
Exit codes: 0 ok, 2 usage/invalid input, 3 runtime failure, 130 interrupted.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROG = "systemd-service.py"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
UNIT_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._@-]*$")
DEFAULT_PATH = "%h/.local/bin:%h/.bun/bin:%h/.opencode/bin:/usr/local/bin:/usr/bin:/bin"
SYSTEM_PATH = "/usr/local/bin:/usr/bin:/bin"
HEALTH_COMMENT = "# health-check: "
INTERVAL_COMMENT = "# health-interval: "
WATCHDOG_COMMENT = "# watchdog-sec: "
EXEC_PREFIXES = "-@:+!"
MAX_CRASH_LOOP_RESTARTS = 3
EMOJI = {
    "title": "\U0001f9e9",
    "info": "\u2139\ufe0f",
    "ok": "\u2705",
    "warn": "\u26a0\ufe0f",
    "fail": "\u274c",
    "run": "\U0001f527",
}


class Failure(Exception):
    """Runtime failure that should exit 3."""


def run(command: list[str], check: bool = False) -> subprocess.CompletedProcess:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    except FileNotFoundError as error:
        raise Failure(f"missing command: {command[0]}") from error
    except subprocess.TimeoutExpired as error:
        raise Failure(f"timed out: {' '.join(command)}") from error
    if check and result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        raise Failure(f"{' '.join(command)} failed: {detail[-1] if detail else result.returncode}")
    return result


def have(binary: str) -> bool:
    return shutil.which(binary) is not None


def systemctl(scope: str, *args: str) -> list[str]:
    command = ["systemctl"] + (["--user"] if scope == "user" else []) + list(args)
    return command


def home_dir() -> Path:
    return Path(os.environ.get("HOME") or Path.home())


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or home_dir() / ".config")


def unit_dir(scope: str) -> Path:
    if scope == "user":
        return xdg_config_home() / "systemd" / "user"
    return Path("/etc/systemd/system")


def data_dir(scope: str) -> Path:
    if scope == "user":
        return Path(os.environ.get("XDG_DATA_HOME") or home_dir() / ".local" / "share")
    return Path("/usr/local/lib")


def healthcheck_script(scope: str, name: str) -> Path:
    return data_dir(scope) / "systemd-service" / f"{name}-healthcheck.sh"


def healthcheck_units(scope: str, name: str) -> tuple[Path, Path]:
    base = unit_dir(scope)
    return base / f"{name}-healthcheck.service", base / f"{name}-healthcheck.timer"


def expand_home(value: str) -> str:
    return value.replace("%h", str(home_dir()))


def normalize_name(value: str, flag: str) -> str:
    name = value[:-8] if value.endswith(".service") else value
    if not NAME_RE.match(name):
        raise argparse.ArgumentTypeError(
            f"{flag}: expected a plain unit name like 'bot' (lowercase letters, digits, . _ -), got {value!r}"
        )
    return name


def normalize_exec(value: str, scope: str) -> str:
    command = value.strip()
    if not command:
        raise argparse.ArgumentTypeError("--exec: expected a command, got an empty string")
    first = shlex.split(command)[0]
    if first.startswith("~/"):
        if scope != "user":
            raise argparse.ArgumentTypeError(
                "--exec: '~/' only works in a user unit; pass an absolute path for --scope system"
            )
        command = command.replace("~/", "%h/", 1)
        return command
    if not first.startswith("/"):
        raise argparse.ArgumentTypeError(
            "--exec: systemd runs no shell and needs an absolute path or '~/'; "
            f"got {first!r}. Wrap it in a script under ~/.local/bin."
        )
    return command


def build_unit(args: argparse.Namespace) -> str:
    target = "default.target" if args.scope == "user" else "multi-user.target"
    lines = [
        "[Unit]",
        f"Description={args.description or args.name + ' service'}",
        "After=network-online.target",
        "# Never give up restarting: a clean exit or a crash must both come back.",
        "StartLimitIntervalSec=0",
    ]
    if args.health_cmd:
        lines.append(f"{HEALTH_COMMENT}{args.health_cmd}")
    if args.health_interval:
        lines.append(f"{INTERVAL_COMMENT}{args.health_interval}")
    if args.watchdog_sec:
        lines.append(f"{WATCHDOG_COMMENT}{args.watchdog_sec}")
    lines += ["", "[Service]"]
    if args.watchdog_sec:
        lines += ["Type=notify", f"WatchdogSec={args.watchdog_sec}", "NotifyAccess=main"]
    else:
        lines.append("Type=simple")
    if args.run_as and args.scope == "system":
        lines.append(f"User={args.run_as}")
    lines += [
        f"ExecStart={args.exec}",
        "Restart=always",
        f"RestartSec={args.restart_sec}",
        f"Environment=PATH={args.path or (DEFAULT_PATH if args.scope == 'user' else SYSTEM_PATH)}",
    ]
    if args.workdir:
        lines.append(f"WorkingDirectory={args.workdir}")
    if args.environment_file:
        lines.append(f"EnvironmentFile={args.environment_file}")
    lines += ["", "[Install]", f"WantedBy={target}", ""]
    return "\n".join(lines)


def parse_unit_text(text: str) -> dict[str, str]:
    facts: dict[str, str] = {}
    fields = {
        "exec": "ExecStart=",
        "restart": "Restart=",
        "workdir": "WorkingDirectory=",
        "environment_file": "EnvironmentFile=",
        "type": "Type=",
    }
    comments = {"health": HEALTH_COMMENT, "health_interval": INTERVAL_COMMENT, "watchdog": WATCHDOG_COMMENT}
    for line in text.splitlines():
        stripped = line.strip()
        for key, prefix in comments.items():
            if stripped.startswith(prefix) and key not in facts:
                facts[key] = stripped[len(prefix):].strip()
        for key, prefix in fields.items():
            if stripped.startswith(prefix) and key not in facts:
                facts[key] = stripped.split("=", 1)[1].strip()
    return facts


def parse_unit(path: Path) -> dict[str, str]:
    return parse_unit_text(path.read_text(encoding="utf-8"))


def strip_exec_prefixes(token: str) -> str:
    index = 0
    while index < len(token) and token[index] in EXEC_PREFIXES:
        index += 1
    return token[index:]


def preflight_unit(body: str, scope: str, ctx: "Printer") -> None:
    """Refuse to install a unit that cannot possibly start.

    With StartLimitIntervalSec=0 a missing binary is not a quick failure: systemd
    restarts it forever, so the install looks healthy while the journal fills with
    exec errors.
    """
    facts = parse_unit_text(body)
    exec_line = facts.get("exec", "")
    if not exec_line:
        raise Failure("unit has no ExecStart; nothing to run")
    if scope != "user" and "%h" in exec_line:
        raise Failure("ExecStart uses %h, which only resolves in user units; use an absolute path")
    tokens = shlex.split(expand_home(exec_line))
    if not tokens:
        raise Failure("ExecStart is empty")
    argv0 = strip_exec_prefixes(tokens[0])
    if not argv0.startswith("/"):
        raise Failure(
            f"ExecStart must be an absolute path, got {argv0!r}; systemd runs no shell and no PATH lookup"
        )
    binary = Path(argv0)
    if not binary.exists():
        raise Failure(
            f"ExecStart binary not found: {binary}. With StartLimitIntervalSec=0 systemd would "
            "restart this forever without ever listening; fix the path or create the file first."
        )
    if not os.access(binary, os.X_OK):
        raise Failure(f"ExecStart is not executable: {binary} (run: chmod +x {binary})")
    workdir = facts.get("workdir", "").lstrip("-")
    if workdir and not Path(expand_home(workdir)).is_dir():
        raise Failure(f"WorkingDirectory does not exist: {workdir}; the service would fail immediately")
    environment_file = facts.get("environment_file", "").lstrip("-")
    if environment_file:
        path = Path(expand_home(environment_file))
        if not path.exists():
            raise Failure(f"EnvironmentFile does not exist: {path}")
        mode = path.stat().st_mode
        if mode & 0o044:
            ctx.line("warn", f"{path} is world-readable; secrets belong in a 0600 file (chmod 600 {path})")


def resolve_unit(scope: str, name: str) -> Path:
    return unit_dir(scope) / f"{name}.service"


def require_systemd() -> None:
    for binary in ("systemctl", "loginctl"):
        if not have(binary):
            raise Failure(f"{binary} not found; this skill needs systemd")


def say(ctx: "Printer", key: str, message: str) -> None:
    ctx.line(key, message)


class Printer:
    def __init__(self, plain: bool, quiet: bool) -> None:
        self.plain = plain
        self.quiet = quiet

    def head(self, message: str) -> None:
        if self.quiet:
            return
        prefix = "" if self.plain else EMOJI["title"] + " "
        print(f"{prefix}{message}")

    def section(self, message: str) -> None:
        if self.quiet:
            return
        prefix = "" if self.plain else EMOJI["info"] + " "
        print(f"\n{prefix}{message}")

    def line(self, key: str, message: str) -> None:
        if self.quiet:
            return
        marker = "" if self.plain else f"{EMOJI.get(key, '')} "
        print(f"  {marker}{message}")

    def table(self, headers: list[str], rows: list[list[str]]) -> None:
        if self.quiet:
            return
        widths = [max(len(row[i]) for row in rows + [headers]) for i in range(len(headers))]
        print("  " + "  ".join(h.ljust(w) for h, w in zip(headers, widths)).rstrip())
        for row in rows:
            print("  " + "  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip())


def emit_json(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def cmd_new(args: argparse.Namespace, ctx: Printer) -> int:
    unit = build_unit(args)
    if args.out == "-":
        if args.quiet:
            return 0
        print(unit, end="")
        return 0
    target = Path(args.out).expanduser()
    if args.dry_run:
        say(ctx, "warn", f"dry run: would write {target}")
        print(unit, end="")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_text(encoding="utf-8") == unit:
        say(ctx, "ok", f"unchanged {target}")
        return 0
    target.write_text(unit, encoding="utf-8")
    say(ctx, "ok", f"wrote {target}")
    return 0


def verify_unit(path: Path, scope: str, ctx: Printer) -> None:
    if not have("systemd-analyze"):
        say(ctx, "warn", "systemd-analyze missing; skipped unit syntax check")
        return
    result = run(["systemd-analyze"] + (["--user"] if scope == "user" else []) + ["verify", str(path)])
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise Failure(f"{path} failed systemd-analyze verify:\n{detail}")


def enable_linger(ctx: Printer) -> None:
    user = os.environ.get("USER") or os.environ.get("LOGNAME") or ""
    if not user:
        raise Failure("cannot read $USER; run loginctl enable-linger <user> yourself")
    state = run(["loginctl", "show-user", user, "-p", "Linger"]).stdout.strip()
    if state.endswith("=yes"):
        say(ctx, "ok", f"linger already enabled for {user}")
        return
    run(["loginctl", "enable-linger", user], check=True)
    say(ctx, "ok", f"linger enabled for {user} (service now survives logout and reboot)")
    if os.geteuid() != 0:
        say(ctx, "info", "if linger fails to stick, run: sudo loginctl enable-linger " + user)


def bash_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def build_healthcheck_script(scope: str, name: str, interval: int, health_cmd: str, path: Path) -> str:
    tokens = " ".join(bash_quote(token) for token in shlex.split(health_cmd))
    scope_flag = "--user " if scope == "user" else ""
    grace_us = interval * 2000000
    return f"""#!/usr/bin/env bash
# Generated by systemd-service.py for {name}.service -- regenerate with:
#   {PROG} install --name {name} --health-cmd {bash_quote(health_cmd)} --health-interval {interval}
set -uo pipefail
unit={bash_quote(name + '.service')}
interval={interval}
health_cmd=({tokens})

# Skip while the unit is still inside its startup grace window: a slow boot must
# not be mistaken for a hang and restarted before it can ever become healthy.
started=$(systemctl {scope_flag}show "$unit" -p ActiveEnterTimestampMonotonic --value 2>/dev/null || true)
uptime=$(cut -d' ' -f1 /proc/uptime 2>/dev/null || true)
if [[ "$started" =~ ^[0-9]+$ && "$started" -gt 0 && -n "$uptime" ]]; then
  age_us=$(( ${{uptime%.*}} * 1000000 - started ))
  if (( age_us > 0 && age_us < {grace_us} )); then
    printf '%s started %sus ago, inside the %ss grace window; skipping\\n' "$unit" "$age_us" "$interval"
    exit 0
  fi
fi

if "${{health_cmd[@]}}" >/dev/null; then
  exit 0
fi

printf 'health check failed: %s; restarting %s\\n' "${{health_cmd[*]}}" "$unit" >&2
if systemctl {scope_flag}restart "$unit"; then
  printf 'restart issued for %s after a failed health probe\\n' "$unit" >&2
  exit 0
fi
printf 'restart of %s FAILED; the unit is still unhealthy\\n' "$unit" >&2
exit 1
"""


def build_healthcheck_service(scope: str, name: str, script: Path, path: str) -> str:
    unit = f"{name}-healthcheck"
    return "\n".join([
        "[Unit]",
        f"Description=Health check for {name}.service",
        "After=network-online.target",
        "",
        "[Service]",
        "Type=oneshot",
        f"ExecStart=/bin/bash {script}",
        f"Environment=PATH={path or (DEFAULT_PATH if scope == 'user' else SYSTEM_PATH)}",
        f"SyslogIdentifier={unit}",
        "",
    ])


def build_healthcheck_timer(name: str, interval: int) -> str:
    return "\n".join([
        "[Unit]",
        f"Description=Check {name}.service health every {interval}s",
        "",
        "[Timer]",
        f"OnBootSec={interval}s",
        f"OnUnitActiveSec={interval}s",
        "AccuracySec=10s",
        f"Unit={name}-healthcheck.service",
        "",
        "[Install]",
        "WantedBy=timers.target",
        "",
    ])


def write_text(path: Path, body: str, mode: int | None = None) -> bool:
    """Write when changed; return whether the file changed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == body:
        if mode is not None and (path.stat().st_mode & 0o777) != mode:
            path.chmod(mode)
            return True
        return False
    path.write_text(body, encoding="utf-8")
    if mode is not None:
        path.chmod(mode)
    return True


def install_healthcheck(scope: str, name: str, interval: int, health_cmd: str, path: str, ctx: Printer) -> None:
    script = healthcheck_script(scope, name)
    service_path, timer_path = healthcheck_units(scope, name)
    write_text(script, build_healthcheck_script(scope, name, interval, health_cmd, script), 0o755)
    say(ctx, "ok", f"healthcheck script {script}")
    write_text(service_path, build_healthcheck_service(scope, name, script, path))
    say(ctx, "ok", f"health service {service_path}")
    write_text(timer_path, build_healthcheck_timer(name, interval))
    say(ctx, "ok", f"health timer {timer_path}")
    for unit in (service_path, timer_path):
        verify_unit(unit, scope, ctx)
    run(systemctl(scope, "enable", timer_path.name), check=True)
    run(systemctl(scope, "start", timer_path.name), check=True)
    state = run(systemctl(scope, "is-active", timer_path.name)).stdout.strip()
    if state != "active":
        raise Failure(f"{timer_path.name} did not start (is-active={state or 'unknown'}); health is unguarded")
    say(ctx, "ok", f"health timer armed: restarts {name}.service if {health_cmd} fails (every {interval}s)")


def remove_healthcheck(scope: str, name: str, ctx: Printer) -> None:
    service_path, timer_path = healthcheck_units(scope, name)
    if not service_path.exists() and not timer_path.exists():
        return
    run(systemctl(scope, "disable", "--now", timer_path.name))
    for unit in (timer_path, service_path):
        unit.unlink(missing_ok=True)
    healthcheck_script(scope, name).unlink(missing_ok=True)
    run(systemctl(scope, "daemon-reload"))
    say(ctx, "ok", "removed the health timer (--health-interval 0)")


def cmd_install(args: argparse.Namespace, ctx: Printer) -> int:
    require_systemd()
    source = Path(args.unit).expanduser() if args.unit else None
    unit_path = resolve_unit(args.scope, args.name)
    body = source.read_text(encoding="utf-8") if source else build_unit(args)
    if args.scope == "system" and os.geteuid() != 0:
        raise Failure("--scope system needs root: sudo " + PROG + " install --scope system --name " + args.name)
    preflight_unit(body, args.scope, ctx)
    if args.dry_run:
        say(ctx, "warn", f"dry run: would install {unit_path} and enable it")
        return 0
    unit_path.parent.mkdir(parents=True, exist_ok=True)
    changed = not unit_path.exists() or unit_path.read_text(encoding="utf-8") != body
    if changed:
        unit_path.write_text(body, encoding="utf-8")
        say(ctx, "ok", f"installed {unit_path}")
    else:
        say(ctx, "ok", f"already current {unit_path}")
    verify_unit(unit_path, args.scope, ctx)
    run(systemctl(args.scope, "daemon-reload"), check=True)
    run(systemctl(args.scope, "enable", unit_path.name), check=True)
    say(ctx, "ok", f"enabled (starts at {'login' if args.scope == 'user' else 'boot'})")
    if args.scope == "user":
        enable_linger(ctx)
    run(systemctl(args.scope, "restart", unit_path.name), check=True)
    active = run(systemctl(args.scope, "is-active", unit_path.name)).stdout.strip()
    if active != "active":
        raise Failure(f"{unit_path.name} did not start: is-active={active or 'unknown'}; check journalctl")
    say(ctx, "ok", f"active {unit_path.name}")
    facts = parse_unit_text(body)
    health_cmd = args.health_cmd or facts.get("health", "")
    interval = args.health_interval or int(facts.get("health_interval") or 0)
    if interval and not health_cmd:
        raise Failure("--health-interval needs a health command (--health-cmd or the unit's recorded one)")
    if interval:
        install_healthcheck(args.scope, args.name, interval, health_cmd, args.path, ctx)
    elif health_cmd:
        remove_healthcheck(args.scope, args.name, ctx)
    return cmd_status(
        argparse.Namespace(scope=args.scope, name=args.name, plain=args.plain, quiet=args.quiet, json_out=args.json_out),
        ctx,
    )


def show_props(scope: str, name: str) -> dict[str, str]:
    props = ["ActiveState", "SubState", "MainPID", "NRestarts", "UnitFileState", "FragmentPath",
             "ExecMainStartTimestamp", "ActiveEnterTimestampMonotonic"]
    result = run(systemctl(scope, "show", "-p", ",".join(props), f"{name}.service"), check=True)
    facts: dict[str, str] = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            facts[key] = value.strip()
    return facts


def timer_state(scope: str, name: str) -> str:
    result = run(systemctl(scope, "is-active", f"{name}-healthcheck.timer"))
    return result.stdout.strip() or "unknown"


def journal_tail(scope: str, name: str, lines: int = 3, since: str = "") -> list[str]:
    if not have("journalctl"):
        return []
    command = ["journalctl"] + (["--user"] if scope == "user" else []) \
        + ["-u", f"{name}.service", "-n", str(lines), "--no-pager", "-o", "cat", "-p", "warning"]
    if since:
        # Only the current run: stale warnings from an earlier life of the unit
        # read like a live problem.
        command += ["--since", since]
    result = run(command)
    return [line for line in result.stdout.strip().splitlines() if line.strip()]


def cmd_status(args: argparse.Namespace, ctx: Printer) -> int:
    require_systemd()
    unit_path = resolve_unit(args.scope, args.name)
    if not unit_path.exists():
        raise Failure(f"unit not installed: {unit_path} (run: {PROG} install --name {args.name})")
    facts = show_props(args.scope, args.name)
    meta = parse_unit(unit_path)
    linger = "n/a"
    if args.scope == "user":
        user = os.environ.get("USER", "")
        linger = run(["loginctl", "show-user", user, "-p", "Linger"]).stdout.strip().split("=")[-1] or "unknown"
    health_timer = timer_state(args.scope, args.name) if meta.get("health_interval") else "off"
    payload = {
        "unit": str(unit_path),
        "active": facts.get("ActiveState", "unknown"),
        "sub": facts.get("SubState", "unknown"),
        "pid": facts.get("MainPID", "0"),
        "restarts": facts.get("NRestarts", "0"),
        "unit_file_state": facts.get("UnitFileState", "unknown"),
        "linger": linger,
        "started": facts.get("ExecMainStartTimestamp", ""),
        "health": meta.get("health", ""),
        "health_interval": meta.get("health_interval", "0"),
        "health_timer": health_timer,
        "watchdog": meta.get("watchdog", "0"),
    }
    if args.json_out:
        emit_json(payload)
    elif not ctx.quiet:
        ctx.section(f"STATUS {args.name}.service ({args.scope})")
        ctx.table(["FIELD", "VALUE"], [
            ["active", payload["active"] + " / " + payload["sub"]],
            ["pid", payload["pid"]],
            ["restarts", payload["restarts"]],
            ["enabled", payload["unit_file_state"]],
            ["linger", payload["linger"]],
            ["since", payload["started"] or "-"],
            ["health cmd", payload["health"] or "-"],
            ["health timer", payload["health_timer"]],
            ["watchdog", payload["watchdog"] + "s" if payload["watchdog"] != "0" else "-"],
        ])
        warnings = journal_tail(args.scope, args.name, since=payload["started"])
        for line in warnings:
            ctx.line("warn", line[:140])
    if payload["active"] != "active":
        return 3
    if payload["unit_file_state"] not in ("enabled", "static", "generated") and args.scope == "user":
        ctx.line("warn", f"unit not enabled ({payload['unit_file_state']}); it will not start at login")
    if args.scope == "user" and linger != "yes":
        ctx.line("warn", "linger off: the service stops at logout")
    return 0


def wait_for_restart(scope: str, name: str, old_pid: str, timeout: int) -> tuple[str, str]:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        facts = show_props(scope, name)
        pid = facts.get("MainPID", "0")
        if pid not in ("0", old_pid) and facts.get("ActiveState") == "active":
            return pid, facts.get("NRestarts", "0")
        time.sleep(0.5)
    return "", ""


def wait_for_health(health_cmd: str, timeout: int) -> float | None:
    """Poll the health probe; return seconds until it passed, or None if it never did."""
    started = time.monotonic()
    deadline = started + max(timeout, 0)
    while True:
        if run(shlex.split(health_cmd)).returncode == 0:
            return time.monotonic() - started
        if time.monotonic() >= deadline:
            return None
        time.sleep(1)


def cmd_test(args: argparse.Namespace, ctx: Printer) -> int:
    require_systemd()
    unit_path = resolve_unit(args.scope, args.name)
    if not unit_path.exists():
        raise Failure(f"unit not installed: {unit_path} (run: {PROG} install --name {args.name})")
    meta = parse_unit(unit_path)
    health = args.health_cmd or meta.get("health", "")
    interval = int(meta.get("health_interval") or 0)
    facts = show_props(args.scope, args.name)
    checks: list[dict[str, object]] = []
    if facts.get("ActiveState") != "active":
        raise Failure(f"{args.name}.service is not active ({facts.get('ActiveState')}); install and start it first")
    old_pid = facts.get("MainPID", "0")
    restarts_before = int(facts.get("NRestarts") or 0)
    checks.append({"check": "running before kill", "passed": True, "evidence": f"pid {old_pid}"})
    if old_pid in ("0", ""):
        raise Failure("no MainPID; is this a oneshot unit? crash-restart testing needs a long-running service")

    run(["kill", "-9", old_pid])
    say(ctx, "warn", f"sent SIGKILL to pid {old_pid}")
    new_pid, restarts = wait_for_restart(args.scope, args.name, old_pid, args.wait)
    if new_pid:
        time.sleep(1)  # let systemd bump NRestarts before we read it as evidence
        restarts = show_props(args.scope, args.name).get("NRestarts", restarts)
    restarts_after = int(restarts or restarts_before)
    delta = restarts_after - restarts_before
    checks.append({
        "check": "restart after crash",
        "passed": bool(new_pid),
        "evidence": f"new pid {new_pid}, restarts {restarts_after}" if new_pid else f"still down after {args.wait}s",
    })
    if not new_pid:
        raise Failure(f"{args.name}.service did not restart within {args.wait}s; check Restart=always and journal")
    looped = delta > MAX_CRASH_LOOP_RESTARTS
    checks.append({
        "check": "no crash loop",
        "passed": not looped,
        "evidence": f"{delta} restart(s) after one kill" + (f" (max {MAX_CRASH_LOOP_RESTARTS})" if looped else ""),
    })
    if looped:
        for line in journal_tail(args.scope, args.name, 5, since=facts.get("ExecMainStartTimestamp", "")):
            say(ctx, "fail", line[:140])
        raise Failure(
            f"crash loop detected: {delta} restarts after a single kill; the service exits before it is healthy"
        )

    if health:
        elapsed = wait_for_health(health, args.health_wait)
        checks.append({
            "check": "healthy after restart",
            "passed": elapsed is not None,
            "evidence": f"{health} passed after {elapsed:.0f}s" if elapsed is not None
            else f"{health} still failing after {args.health_wait}s",
        })
    else:
        say(ctx, "warn", "no health command recorded; pass --health-cmd (and --health-interval) so health is provable")

    if args.stable_sec:
        time.sleep(args.stable_sec)
        stable = show_props(args.scope, args.name)
        if int(stable.get("NRestarts") or 0) > restarts_after:
            checks.append({
                "check": "stays up",
                "passed": False,
                "evidence": f"NRestarts rose to {stable.get('NRestarts')} during {args.stable_sec}s",
            })
        else:
            checks.append({
                "check": "stays up",
                "passed": True,
                "evidence": f"NRestarts steady at {restarts_after} for {args.stable_sec}s",
            })
        facts = stable

    run(systemctl(args.scope, "restart", f"{args.name}.service"), check=True)
    facts = show_props(args.scope, args.name)
    checks.append({
        "check": "restart via systemctl",
        "passed": facts.get("ActiveState") == "active",
        "evidence": f"active {facts.get('SubState')}, pid {facts.get('MainPID')}",
    })
    enabled = facts.get("UnitFileState") in ("enabled", "static", "generated")
    checks.append({
        "check": "starts at login/boot",
        "passed": enabled,
        "evidence": f"UnitFileState={facts.get('UnitFileState')}",
    })
    if args.scope == "user":
        user = os.environ.get("USER", "")
        linger_ok = run(["loginctl", "show-user", user, "-p", "Linger"]).stdout.strip().endswith("yes")
        checks.append({"check": "survives logout", "passed": linger_ok, "evidence": f"Linger={'yes' if linger_ok else 'no'}"})
    if interval:
        armed = timer_state(args.scope, args.name)
        checks.append({
            "check": "health timer armed",
            "passed": armed == "active",
            "evidence": f"is-active={armed}, every {interval}s",
        })
    if health:
        # A restart needs time to bind its port; polling here is what makes the
        # final "is it actually serving again" claim true instead of a race.
        elapsed = wait_for_health(health, args.health_wait)
        checks.append({
            "check": "health command",
            "passed": elapsed is not None,
            "evidence": f"{health} passed after {elapsed:.0f}s" if elapsed is not None
            else f"{health} still failing after {args.health_wait}s",
        })

    payload = {"unit": f"{args.name}.service", "scope": args.scope, "checks": checks,
               "passed": all(bool(item["passed"]) for item in checks)}
    if args.json_out:
        emit_json(payload)
    else:
        ctx.section(f"PROVE {args.name}.service ({args.scope})")
        ctx.table(["CHECK", "RESULT", "EVIDENCE"], [
            [str(item["check"]), "PASS" if item["passed"] else "FAIL", str(item["evidence"])]
            for item in checks
        ])
        for line in journal_tail(args.scope, args.name, since=facts.get("ExecMainStartTimestamp", "")):
            say(ctx, "warn", line[:140])
    failed = [str(item["check"]) for item in checks if not item["passed"]]
    if failed:
        raise Failure(f"failed checks: {', '.join(failed)}; see the table and journal above")
    say(ctx, "ok", f"{args.name}.service survives crashes, logout and reboot, and is healthy again")
    return 0


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--name", type=lambda v: normalize_name(v, "--name"), required=True,
                        help="unit name without .service, e.g. bot")
    common.add_argument("--scope", choices=("user", "system"), default="user",
                        help="user unit (default, no root) or system unit (root)")
    common.add_argument("--json", dest="json_out", action="store_true", help="machine-readable output")
    common.add_argument("--plain", action="store_true", help="ASCII output, no emoji")
    common.add_argument("--quiet", action="store_true", help="no human output")

    unit_flags = argparse.ArgumentParser(add_help=False)
    unit_flags.add_argument("--exec", type=str, default="",
                           help="absolute command or ~/path (systemd runs no shell)")
    unit_flags.add_argument("--description", default="", help="unit Description")
    unit_flags.add_argument("--restart-sec", type=int, default=10, help="delay before restart (default 10)")
    unit_flags.add_argument("--path", default="", help="PATH the unit runs with")
    unit_flags.add_argument("--workdir", default="", help="WorkingDirectory for the unit")
    unit_flags.add_argument("--environment-file", default="",
                           help="EnvironmentFile with secrets (install warns if world-readable)")
    unit_flags.add_argument("--health-cmd", default="", help="probe run by 'test', 'status' and the health timer")
    unit_flags.add_argument("--health-interval", type=int, default=0,
                           help="generate a health-check timer every N seconds (0 = off)")
    unit_flags.add_argument("--watchdog-sec", type=int, default=0,
                           help="Type=notify + WatchdogSec for apps that call sd_notify")
    unit_flags.add_argument("--run-as", default="", help="User= for --scope system")

    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Create, install and prove a systemd service that survives crashes, logout and reboot, and stays healthy.",
        epilog="Exit codes: 0 ok, 2 usage, 3 runtime failure, 130 interrupted.",
    )
    parser.add_argument("--plain", action="store_true", help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", parents=[common, unit_flags], help="write a hardened unit file")
    new.add_argument("--out", default="-", help="write to this path ('-' prints it, default)")
    new.add_argument("--dry-run", action="store_true", help="print the plan without writing")
    new.set_defaults(func=cmd_new)

    install = sub.add_parser("install", parents=[common, unit_flags], help="preflight, install, enable and start")
    install.add_argument("--unit", default="", help="install this unit file instead of generating one")
    install.add_argument("--dry-run", action="store_true", help="print the plan without changing anything")
    install.set_defaults(func=cmd_install)

    test = sub.add_parser("test", parents=[common], help="kill -9 and prove restart, health, enablement and linger")
    test.add_argument("--wait", type=int, default=45, help="seconds to wait for the restart (default 45)")
    test.add_argument("--health-wait", type=int, default=60,
                      help="seconds to wait for the health probe after the restart (default 60)")
    test.add_argument("--health-cmd", default="", help="probe to run after the restart (defaults to the unit's)")
    test.add_argument("--stable-sec", type=int, default=2,
                      help="watch this long after the restart for a crash loop (0 skips)")
    test.set_defaults(func=cmd_test)

    status = sub.add_parser("status", parents=[common], help="show state, restarts, health timer and warnings")
    status.set_defaults(func=cmd_status)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in ("new", "install"):
        if not args.exec and not getattr(args, "unit", ""):
            parser.error("--exec is required (absolute command or ~/path)")
        if args.exec:
            try:
                args.exec = normalize_exec(args.exec, args.scope)
            except argparse.ArgumentTypeError as error:
                parser.error(str(error))
        if args.scope == "system" and "%h" in args.path:
            parser.error("--path: %h is a user-unit token; pass absolute paths for --scope system")
        if args.health_interval < 0:
            parser.error("--health-interval: expected seconds >= 0")
        if args.watchdog_sec < 0:
            parser.error("--watchdog-sec: expected seconds >= 0")
        if args.watchdog_sec and args.health_interval:
            parser.error("--watchdog-sec and --health-interval both guard liveness; pick one")
    ctx = Printer(args.plain, args.quiet)
    try:
        return args.func(args, ctx)
    except Failure as error:
        print(f"error: {error}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
