#!/usr/bin/env bash
# Update linux-config and install OpenCode + Claude Code on a Termux phone.
set -euo pipefail

cli_emoji() {
  [ "${CLI_PLAIN:-0}" = 1 ] || printf '%s ' "$1"
}

info() { printf '%s%s\n' "$(cli_emoji 'ℹ️')" "$1"; }
ok() { printf '%s%s\n' "$(cli_emoji '✅')" "$1"; }
fail() { printf '%sFAIL: %s\n' "$(cli_emoji '❌')" "$1" >&2; }

usage() {
  printf '%s' "$(cli_emoji '📖')"
  cat <<'EOF'
Usage: ./scripts/executable_setup-termux-agents.sh [options]

Connects to a Termux phone over SSH, updates the ~/linux-config git checkout,
and installs OpenCode (native Android build) plus Claude Code (2.1.112 npm
JS build; newer native binaries fail on Android/Termux).

Options:
  --host HOST       SSH host (or set TERMUX_HOST; required)
  --port PORT       SSH port (default: 8022)
  --user USER       SSH user (default: u0_a417)
  --skip-lc         Do not update linux-config / run refresh-config
  --skip-opencode   Do not install OpenCode
  --skip-claude     Do not install Claude Code
  --plain           ASCII output instead of emojis
  -h, --help        Show this help

The remote account must already accept key-based SSH and be Termux on aarch64.
EOF
}

host="${TERMUX_HOST:-}"
port=8022
user=u0_a417
skip_lc=0
skip_opencode=0
skip_claude=0
plain=0

while [ $# -gt 0 ]; do
  case "$1" in
    --host) host="${2:?--host needs a value}"; shift 2 ;;
    --port) port="${2:?--port needs a value}"; shift 2 ;;
    --user) user="${2:?--user needs a value}"; shift 2 ;;
    --skip-lc) skip_lc=1; shift ;;
    --skip-opencode) skip_opencode=1; shift ;;
    --skip-claude) skip_claude=1; shift ;;
    --plain) plain=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) fail "Unknown option: $1"; usage >&2; exit 2 ;;
  esac
done

if [ "$plain" = 1 ]; then
  CLI_PLAIN=1
fi

if [ -z "$host" ]; then
  fail "--host HOST (or TERMUX_HOST) is required"
  usage >&2
  exit 2
fi

if ! command -v ssh >/dev/null 2>&1; then
  fail "ssh is required locally"
  exit 1
fi

info "Connecting to ${user}@${host}:${port} ..."

ssh -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=15 -o ServerAliveCountMax=4 -p "$port" "${user}@${host}" \
  "bash -s -- '$skip_lc' '$skip_opencode' '$skip_claude' '$plain'" <<'REMOTE'
set -euo pipefail

skip_lc="$1"
skip_opencode="$2"
skip_claude="$3"
plain="$4"

cli_emoji() {
  [ "$plain" = 1 ] || printf '%s ' "$1"
}
info() { printf '%s%s\n' "$(cli_emoji 'ℹ️')" "$1"; }
ok() { printf '%s%s\n' "$(cli_emoji '✅')" "$1"; }
fail() { printf '%sFAIL: %s\n' "$(cli_emoji '❌')" "$1" >&2; }

[ "$(uname -m)" = "aarch64" ] || { fail "Expected aarch64 Termux, got $(uname -m)"; exit 1; }
command -v pkg >/dev/null 2>&1 || { fail "Not Termux: pkg not found"; exit 1; }

free_mb() {
  df -k "$HOME" 2>/dev/null | awk 'NR==2 { print int($4 / 1024) }'
}

if [ "$skip_lc" = 0 ]; then
  lc_dir="$HOME/linux-config"
  if [ -d "$lc_dir/.git" ]; then
    info "Updating linux-config ..."
    cd "$lc_dir"
    git fetch origin
    if ! git pull --rebase --autostash; then
      fail "git pull needed manual conflict resolution; resolve in $lc_dir then rerun"
      exit 1
    fi
    ok "linux-config updated: $(git log --oneline -1)"
  else
    fail "$lc_dir is not a git checkout; skipped lc update"
  fi
else
  info "Skipping lc update"
fi

if [ "$(free_mb || echo 0)" -lt 900 ]; then
  info "Low storage ($(free_mb)MB free); clearing npm/apt caches ..."
  npm cache clean --force >/dev/null 2>&1 || true
  apt-get clean >/dev/null 2>&1 || true
  info "Storage after cleanup: $(free_mb)MB free"
fi

if [ "$skip_opencode" = 0 ]; then
  if command -v opencode >/dev/null 2>&1; then
    ok "OpenCode already installed: $(opencode --version 2>&1 | head -1)"
  elif [ -x "$PREFIX/bin/opencode2" ]; then
    ln -sf "$PREFIX/bin/opencode2" "$PREFIX/bin/opencode"
    ok "OpenCode linked: $(opencode --version 2>&1 | head -1)"
  else
    info "Installing OpenCode (Astreele native Android build) ..."
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    rm -f "$PREFIX/etc/apt/sources.list.d/opencode-android.list" \
      "$PREFIX/etc/apt/trusted.gpg.d/opencode-android.gpg"
    curl -fsSL --retry 3 \
      https://raw.githubusercontent.com/astreele/opencode-android/master/install.sh \
      -o "$tmp/install.sh"
    bash "$tmp/install.sh" --zip --force
    rm -rf "$tmp"
    trap - EXIT
    command -v opencode >/dev/null 2>&1 || { fail "opencode not on PATH after install"; exit 1; }
    ok "OpenCode installed: $(opencode --version 2>&1 | head -1)"
  fi
else
  info "Skipping OpenCode install"
fi

if [ "$skip_claude" = 0 ]; then
  if command -v claude >/dev/null 2>&1; then
    ok "Claude Code already installed: $(claude --version 2>&1 | head -1)"
  else
    info "Installing Claude Code (2.1.112 JS build via npm) ..."
    # Native linux-arm64-musl builds (2.1.113+) are ET_EXEC and fail on Termux
    # with "unexpected e_type: 2"; 2.1.112 is the last JS-based version.
    rm -f "$PREFIX/bin/claude-musl" "$PREFIX/bin/claude-musl-update" \
      "$PREFIX/lib/ld-musl-aarch64.so.1"
    rm -rf "$PREFIX/libexec/claude-musl" "$PREFIX/share/doc/claude-musl"
    npm install -g @anthropic-ai/claude-code@2.1.112 --no-audit --no-fund
    command -v claude >/dev/null 2>&1 || { fail "claude not on PATH after install"; exit 1; }
    ok "Claude Code installed: $(claude --version 2>&1 | head -1)"
  fi
else
  info "Skipping Claude Code install"
fi

echo
info "Final checks:"
printf '  lc:       %s\n' "$(readlink -f "$HOME/linux-config")"
printf '  opencode: %s -> %s\n' "$(command -v opencode || echo missing)" "$(opencode --version 2>&1 | head -1 || true)"
printf '  claude:   %s -> %s\n' "$(command -v claude || echo missing)" "$(claude --version 2>&1 | head -1 || true)"
printf '  storage:  %sMB free\n' "$(free_mb)"
ok "Termux agents setup complete"
REMOTE
