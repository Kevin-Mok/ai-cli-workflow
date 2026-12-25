#!/bin/bash
# Install/refresh Claude Code plugins and enable the daily skills-update timer.
# Runs again only when this file or its inputs change; setup-dotfiles passes --force.
set -uo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
for arg in "$@"; do
  case "$arg" in
    --force) ;;
    *) printf 'error: unknown option: %s\n' "$arg" >&2; exit 2 ;;
  esac
done
sync_live="$HOME/scripts/claude-plugins-sync"
sync_checkout="$repo/scripts/executable_claude-plugins-sync"
if [ -x "$sync_live" ]; then
    "$sync_live"
elif [ -f "$sync_checkout" ]; then
    bash "$sync_checkout"
else
    printf 'error: claude-plugins-sync is at neither %s nor %s\n' "$sync_live" "$sync_checkout" >&2
    exit 1
fi
sync_status=$?
if [ "$sync_status" = 126 ] || [ "$sync_status" = 127 ]; then
    printf 'error: cannot run claude-plugins-sync (exit %s); fix its permissions or path\n' "$sync_status" >&2
    exit "$sync_status"
fi
if [ "$sync_status" != 0 ]; then
    echo "claude-plugins-sync reported failures" >&2
fi
if command -v systemctl >/dev/null 2>&1; then
    systemctl --user disable --now claude-plugins-sync.timer 2>/dev/null || true
    rm -f "$HOME/.config/systemd/user/claude-plugins-sync."{service,timer}
    systemctl --user daemon-reload
    if [ -f "$HOME/.config/systemd/user/skills-update.timer" ]; then
        systemctl --user enable --now skills-update.timer
    else
        echo "skills-update.timer is not synced yet; rerun this script after the first bmoi sync" >&2
    fi
fi
