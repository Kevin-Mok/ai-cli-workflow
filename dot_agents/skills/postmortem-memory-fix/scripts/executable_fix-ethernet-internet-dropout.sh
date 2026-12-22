#!/usr/bin/env bash
# Registered permanent fix for a wired-Ethernet Internet dropout.
#
# Delegates to the repo watchdog script so the reviewed knowledge base and the
# live systemd timer cannot drift apart. Runs one pass, applies the verified
# down/up repair when the Internet is unreachable, escalates only on a later
# pass, and exits 0 when reachability is restored.
#
# See dot_agents/skills/postmortem-memory-fix/references/network-connectivity.md.

set -uo pipefail

skill_scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"

find_watchdog() {
  local candidate
  for candidate in \
    "${skill_scripts}/../../../../scripts/executable_ethernet-watchdog" \
    "${HOME}/linux-config/scripts/executable_ethernet-watchdog"; do
    if [ -x "$candidate" ]; then
      (cd "$(dirname "$candidate")" && printf '%s/%s\n' "$PWD" "$(basename "$candidate")")
      return 0
    fi
  done
  return 1
}

if ! watchdog="$(find_watchdog)"; then
  printf 'Cannot find scripts/executable_ethernet-watchdog; run it from the linux-config checkout.\n' >&2
  exit 2
fi

read_only=0
for argument in "$@"; do
  case "$argument" in
    --check|--status|--diagnose|-h|--help) read_only=1 ;;
  esac
done

if [ "$read_only" -eq 0 ] && [ "$(id -u)" -ne 0 ] && [ "${ETHERNET_WATCHDOG_ALLOW_NONROOT:-0}" != 1 ]; then
  if command -v sudo >/dev/null 2>&1; then
    if sudo -n true 2>/dev/null; then
      exec sudo -n "$watchdog" "$@"
    fi
    if [ -t 0 ]; then
      exec sudo "$watchdog" "$@"
    fi
  fi
  printf 'Repair needs root; this run has no usable sudo. Run it manually:\n  sudo %s\n' "$watchdog" >&2
  exit 2
fi

exec "$watchdog" "$@"
