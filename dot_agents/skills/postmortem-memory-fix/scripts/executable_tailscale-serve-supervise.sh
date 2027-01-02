#!/usr/bin/env bash
# Keep a Tailscale `serve` backend alive as a user systemd unit.
#
# `tailscale serve --bg PORT` proxies the tailnet URL to a local port. When that
# local server dies, the proxy answers 502 and every tailnet URL on the entry
# breaks. This script installs (or removes) a user unit that supervises the
# backend, so a crash or reboot no longer takes the tailnet URL down.
#
# Usage:
#   tailscale-serve-supervise --port 8787 --exec "scripts/run.sh serve --port 8787" \
#     --workdir /mnt/usb-8tb/discord-archive --requires-mount /mnt/usb-8tb --replace
#   tailscale-serve-supervise --port 8787 --status
#   tailscale-serve-supervise --port 8787 --uninstall
#
# Exit codes: 0 success, 2 usage or invalid input, 3 runtime failure.

set -euo pipefail

prog="tailscale-serve-supervise"
unit_dir="${TAILSCALE_SERVE_UNIT_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user}"
# Test seam: the mocked suites replace the kill builtin, which PATH cannot shadow.
kill_cmd="${TAILSCALE_SERVE_KILL:-kill}"

port=""
exec_cmd=""
workdir=""
path_prefixes=()
requires_mount=""
mode="install"
replace=0
json=0
plain=0

usage() {
  cat <<EOF
Usage: $prog --port N --exec "COMMAND" [options]

Supervises a Tailscale serve backend with a user systemd unit, so the tailnet
proxy stops answering 502 when the backend process dies or the machine reboots.

Required for install:
  --port N              Local port the tailscale serve proxy points at.
  --exec "COMMAND"      Command that runs the backend; launched through sh -lc.

Options:
  --workdir DIR         Working directory for the backend (default: \$HOME).
  --path DIR            Prepend DIR to the unit's PATH (repeatable, e.g. for bun).
  --requires-mount PATH Delay start until PATH is mounted (for servers on USB).
  --replace             Stop a non-unit process already holding the port.
  --status              Report unit state and whether the port is listening.
  --uninstall           Disable and remove the unit.
  --dry-run             Print the unit and planned commands, change nothing.
  --json                Emit machine-readable output for --status.
  --plain               Disable emoji glyphs in human output.
  -h, --help            This help.

Examples:
  $prog --port 8787 --exec "scripts/run.sh serve --port 8787" \\
    --workdir /mnt/usb-8tb/discord-archive --requires-mount /mnt/usb-8tb --replace
  $prog --port 8787 --status --json
EOF
}

die() {
  printf '%s: %s\n' "$prog" "$*" >&2
  exit 2
}

fail() {
  printf '%s: %s\n' "$prog" "$*" >&2
  exit 3
}

unit_name() {
  printf 'tailscale-serve-backend-%s.service\n' "$port"
}

port_listening() {
  command -v ss >/dev/null 2>&1 || return 1
  [ -n "$(ss -ltnH "sport = :$port" 2>/dev/null)" ]
}

port_pids() {
  local listeners
  listeners="$(ss -ltnpH "sport = :$port" 2>/dev/null || true)"
  printf '%s\n' "$listeners" | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u
}

render_unit() {
  local target="$1"
  {
    printf '[Unit]\n'
    printf 'Description=Tailscale serve backend on 127.0.0.1:%s\n' "$port"
    printf 'After=network-online.target tailscaled.service\n'
    printf 'Wants=network-online.target tailscaled.service\n'
    if [ -n "$requires_mount" ]; then
      printf 'RequiresMountsFor=%s\n' "$requires_mount"
    fi
    printf 'StartLimitIntervalSec=0\n\n'
    printf '[Service]\n'
    printf 'Type=simple\n'
    printf 'WorkingDirectory=%s\n' "$target"
    if [ "${#path_prefixes[@]}" -gt 0 ]; then
      printf 'Environment=PATH=%s:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\n' \
        "$(printf '%s:' "${path_prefixes[@]}" | sed 's/:$//')"
    fi
    printf 'ExecStart=/bin/sh -lc %s\n' "'${exec_cmd//%/%%}'"
    printf 'Restart=always\n'
    printf 'RestartSec=5\n\n'
    printf '[Install]\n'
    printf 'WantedBy=default.target\n'
  }
}

emit() {
  # emit LEVEL MESSAGE
  local level="$1" message="$2" prefix=""
  [ "$json" -eq 1 ] && return 0
  if [ "$plain" -eq 0 ]; then
    case "$level" in
      ok) prefix="✅ " ;;
      warn) prefix="⚠️ " ;;
      err) prefix="❌ " ;;
      step) prefix="➜ " ;;
    esac
  fi
  if [ "$level" = err ]; then
    printf '%s%s\n' "$prefix" "$message" >&2
  else
    printf '%s%s\n' "$prefix" "$message"
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --port) [ "$#" -ge 2 ] || die "--port needs a value"; port="$2"; shift 2 ;;
    --exec) [ "$#" -ge 2 ] || die "--exec needs a value"; exec_cmd="$2"; shift 2 ;;
    --workdir) [ "$#" -ge 2 ] || die "--workdir needs a value"; workdir="$2"; shift 2 ;;
    --path) [ "$#" -ge 2 ] || die "--path needs a value"; path_prefixes+=("$2"); shift 2 ;;
    --requires-mount) [ "$#" -ge 2 ] || die "--requires-mount needs a value"; requires_mount="$2"; shift 2 ;;
    --replace) replace=1; shift ;;
    --status) mode="status"; shift ;;
    --uninstall) mode="uninstall"; shift ;;
    --dry-run) mode="${mode}_dry" ; shift ;;
    --json) json=1; shift ;;
    --plain) plain=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown flag: $1 (see --help)" ;;
  esac
done

case "$mode" in
  status_dry) mode="status" ;;
esac

[ -n "$port" ] || die "--port is required (see --help)"
case "$port" in
  *[!0-9]*) die "--port must be a number, got: $port" ;;
esac
if [ "$port" -lt 1 ] || [ "$port" -gt 65535 ]; then
  die "--port must be 1-65535, got: $port"
fi

command -v systemctl >/dev/null 2>&1 || fail "systemctl is missing; install systemd"
unit="$(unit_name)"
unit_path="${unit_dir}/${unit}"

if [ "$mode" = "status" ]; then
  enabled="$(systemctl --user is-enabled "$unit" 2>/dev/null | head -n1 || true)"
  active="$(systemctl --user is-active "$unit" 2>/dev/null | head -n1 || true)"
  [ -n "$enabled" ] || enabled="absent"
  [ -n "$active" ] || active="inactive"
  listening=0; port_listening && listening=1
  if [ "$json" -eq 1 ]; then
    printf '{"unit":"%s","enabled":"%s","active":"%s","port":%s,"listening":%s}\n' \
      "$unit" "$enabled" "$active" "$port" "$([ "$listening" -eq 1 ] && printf true || printf false)"
  else
    printf 'unit: %s (%s)\n' "$unit" "$unit_path"
    printf 'enabled: %s\nactive: %s\nport %s listening: %s\n' \
      "$enabled" "$active" "$port" "$([ "$listening" -eq 1 ] && printf yes || printf no)"
  fi
  [ "$active" = "active" ] && [ "$listening" -eq 1 ] && exit 0
  exit 3
fi

if [ "$mode" = "uninstall" ] || [ "$mode" = "uninstall_dry" ]; then
  if [ "$mode" = "uninstall_dry" ]; then
    printf 'would run: systemctl --user disable --now %s\nwould remove: %s\n' "$unit" "$unit_path"
    exit 0
  fi
  systemctl --user disable --now "$unit" >/dev/null 2>&1 || true
  rm -f "$unit_path"
  systemctl --user daemon-reload
  emit ok "removed $unit"
  exit 0
fi

[ -n "$exec_cmd" ] || die "--exec is required to install (see --help)"
case "$exec_cmd" in
  *"'"*) die "--exec must not contain a single quote; use a script path instead" ;;
esac

for p in "${path_prefixes[@]}"; do
  [ -d "$p" ] || die "--path is not a directory: $p"
done

if [ -n "$workdir" ]; then
  [ -d "$workdir" ] || die "--workdir is not a directory: $workdir"
  target="$(cd "$workdir" && pwd -P)"
else
  target="$HOME"
fi

if [ -n "$requires_mount" ] && [ "$mode" != "install_dry" ] && ! findmnt -T "$requires_mount" >/dev/null 2>&1; then
  fail "$requires_mount is not mounted; mount it first so the unit can start"
fi

if [ "$mode" != "install_dry" ] && [ "$replace" -eq 0 ] && port_listening; then
  # A stray process (often a nohup from an older session) owns the port.
  pid_list="$(port_pids | paste -sd, -)"
  if ! systemctl --user is-active "$unit" >/dev/null 2>&1; then
    fail "port $port is already used by pid ${pid_list:-unknown}; rerun with --replace to hand it to the unit"
  fi
fi

if [ "$mode" = "install_dry" ]; then
  printf 'unit file: %s\n\n' "$unit_path"
  render_unit "$target"
  printf '\nwould run: systemctl --user daemon-reload\n'
  printf 'would run: systemctl --user enable --now %s\n' "$unit"
  [ "$replace" -eq 1 ] && printf 'would stop stray listeners on port %s before start\n' "$port"
  exit 0
fi

if [ "$replace" -eq 1 ]; then
  for pid in $(port_pids); do
    if ! systemctl --user is-active "$unit" >/dev/null 2>&1; then
      emit step "stopping stray pid $pid on port $port"
      "$kill_cmd" "$pid" 2>/dev/null || true
    fi
  done
  for _ in 1 2 3 4 5; do
    port_listening && sleep 1 || break
  done
  if port_listening; then
    for pid in $(port_pids); do "$kill_cmd" -9 "$pid" 2>/dev/null || true; done
    sleep 1
  fi
  port_listening && fail "port $port is still in use after --replace"
fi

mkdir -p "$unit_dir"
render_unit "$target" > "$unit_path"
emit step "wrote $unit_path"
systemctl --user daemon-reload
systemctl --user enable --now "$unit" >/dev/null
emit step "enabled and started $unit"

for _ in 1 2 3 4 5 6 7 8 9 10; do
  port_listening && break
  sleep 1
done

if port_listening; then
  emit ok "backend for port $port is listening under $unit"
  exit 0
fi

emit err "unit started but port $port is not listening"
printf 'Check: journalctl --user -u %s -n 30 --no-pager\n' "$unit" >&2
exit 3
