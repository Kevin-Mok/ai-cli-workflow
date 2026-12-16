#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script_path="${repo_root}/scripts/executable_setup-jarvis-systemd"
source_unit="${repo_root}/dot_config/systemd/user/jarvis-bridge.service"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
fakebin="$tmp/bin"
mkdir -p "$fakebin" "$tmp/home/.local/bin"
cat > "$fakebin/systemctl" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$SYSTEMCTL_LOG"
case "$*" in
  "--user is-active --quiet jarvis-bridge.service") [[ -f "$SYSTEMCTL_ACTIVE" ]] ;;
  "--user start jarvis-bridge.service"|"--user restart jarvis-bridge.service") touch "$SYSTEMCTL_ACTIVE" ;;
esac
EOF
cat > "$fakebin/systemd-analyze" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$ANALYZE_LOG"
EOF
cat > "$fakebin/loginctl" <<'EOF'
#!/usr/bin/env bash
if [[ "$*" == *show-user* ]]; then
  printf 'yes\n'
fi
EOF
printf '#!/usr/bin/env bash\nexit 0\n' > "$tmp/home/.local/bin/jarvis"
chmod +x "$fakebin/systemctl" "$fakebin/systemd-analyze" "$fakebin/loginctl" "$tmp/home/.local/bin/jarvis"

export HOME="$tmp/home"
export XDG_CONFIG_HOME="$tmp/home/.config"
export PATH="$fakebin:$PATH"
export SYSTEMCTL_LOG="$tmp/systemctl.log"
export SYSTEMCTL_ACTIVE="$tmp/active"
export ANALYZE_LOG="$tmp/analyze.log"

if ! "$script_path" --help > "$tmp/help"; then
  printf 'expected help command to succeed\n' >&2
  exit 1
fi
grep -Fq "Usage: scripts/executable_setup-jarvis-systemd" "$tmp/help"

if ! "$script_path" --check --plain > "$tmp/check"; then
  printf 'expected --check to succeed\n' >&2
  exit 1
fi
grep -Fq "install needed" "$tmp/check"

"$script_path" --plain > "$tmp/run"
dest="$XDG_CONFIG_HOME/systemd/user/jarvis-bridge.service"
cmp -s "$source_unit" "$dest"
grep -Fq "enabled and active: jarvis-bridge.service" "$tmp/run"
grep -Fq -- "--user daemon-reload" "$SYSTEMCTL_LOG"
grep -Fq -- "--user enable jarvis-bridge.service" "$SYSTEMCTL_LOG"
grep -Fq -- "--user start jarvis-bridge.service" "$SYSTEMCTL_LOG"
grep -Fq -- "--user is-active --quiet jarvis-bridge.service" "$SYSTEMCTL_LOG"

: > "$SYSTEMCTL_LOG"
"$script_path" --plain > "$tmp/rerun"
grep -Fq -- "--user restart jarvis-bridge.service" "$SYSTEMCTL_LOG"
grep -Fq "enabled and active: jarvis-bridge.service" "$tmp/rerun"

rm -f "$tmp/home/.local/bin/jarvis"
if "$script_path" --plain > "$tmp/missing" 2>&1; then
  printf 'expected setup to fail without installed jarvis binary\n' >&2
  exit 1
fi
grep -Fq "run refresh-config first" "$tmp/missing"

printf 'PASS: setup-jarvis-systemd installs, enables, starts, and restarts the unit\n'
