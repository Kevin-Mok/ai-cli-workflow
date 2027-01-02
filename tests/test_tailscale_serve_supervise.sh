#!/usr/bin/env bash
# Mocked regression suite for
# dot_agents/skills/postmortem-memory-fix/scripts/executable_tailscale-serve-supervise.sh
# Every systemctl, ss and port check is mocked, so this suite never installs,
# starts or stops a real unit.

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="${repo_root}/dot_agents/skills/postmortem-memory-fix/scripts/executable_tailscale-serve-supervise.sh"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

[[ -x "$script" ]] || fail "script is missing or not executable: $script"

workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT
export MOCK_LOG="${workdir}/commands.log"
mkdir -p "${workdir}/bin" "${workdir}/units"

export PATH="${workdir}/bin:${PATH}"
export TAILSCALE_SERVE_UNIT_DIR="${workdir}/units"

cat > "${workdir}/bin/systemctl" <<'EOF'
#!/usr/bin/env bash
printf 'systemctl %s\n' "$*" >> "$MOCK_LOG"
for argument in "$@"; do
  case "$argument" in
    is-enabled) printf '%s\n' "${MOCK_ENABLED:-enabled}"; [ "${MOCK_ENABLED:-enabled}" = enabled ] && exit 0 || exit 1 ;;
    is-active) printf '%s\n' "${MOCK_ACTIVE:-active}"; [ "${MOCK_ACTIVE:-active}" = active ] && exit 0 || exit 3 ;;
    enable|start) [ -n "${MOCK_UNIT_STARTED:-}" ] && touch "$MOCK_UNIT_STARTED" ;;
  esac
done
exit 0
EOF

cat > "${workdir}/bin/ss" <<'EOF'
#!/usr/bin/env bash
# Report one listener unless the fixture hides or clears it.
[ "${MOCK_NO_LISTENER:-0}" = 1 ] && exit 0
# A cleared stray stops listening until the supervised unit starts it again.
if [ -f "${MOCK_STRAY_CLEARED:-/nonexistent}" ] && [ ! -f "${MOCK_UNIT_STARTED:-/nonexistent}" ]; then
  exit 0
fi
case "$*" in
  *"-ltnH"*|*"-ltnpH"*) printf 'LISTEN 0 512 127.0.0.1:8787 0.0.0.0:* users:("bun",pid=4242,fd=12)\n' ;;
esac
exit 0
EOF

cat > "${workdir}/bin/kill" <<'EOF'
#!/usr/bin/env bash
# Mock kill: records the signal and marks the fake stray listener as cleared.
printf 'kill %s\n' "$*" >> "$MOCK_LOG"
for argument in "$@"; do
  [ "$argument" = 4242 ] && touch "${MOCK_STRAY_CLEARED:-/nonexistent}"
done
exit 0
EOF
export MOCK_STRAY_CLEARED="${workdir}/stray-cleared"
export MOCK_UNIT_STARTED="${workdir}/unit-started"
export TAILSCALE_SERVE_KILL="${workdir}/bin/kill"
chmod +x "${workdir}/bin/systemctl" "${workdir}/bin/ss" "${workdir}/bin/kill"

run() { "$script" "$@"; }

# 1. --help exits 0 and names the typeable command.
run --help > "${workdir}/help.txt" || fail "--help did not exit 0"
grep -q 'Usage: tailscale-serve-supervise' "${workdir}/help.txt" || fail "--help lacks the command name"

# 2. Unknown flag exits 2 and names it.
set +e
run --bogus > /dev/null 2> "${workdir}/err.txt"
rc=$?
set -e
[ "$rc" -eq 2 ] || fail "unknown flag exited $rc, expected 2"
grep -q 'unknown flag: --bogus' "${workdir}/err.txt" || fail "unknown flag message missing"

# 3. Missing --port exits 2.
set +e
run --status > /dev/null 2> "${workdir}/err.txt"
rc=$?
set -e
[ "$rc" -eq 2 ] || fail "missing --port exited $rc, expected 2"
grep -q '\-\-port is required' "${workdir}/err.txt" || fail "--port requirement missing"

# 4. Non-numeric port exits 2 naming the flag.
set +e
run --port 87a7 --status > /dev/null 2> "${workdir}/err.txt"
rc=$?
set -e
[ "$rc" -eq 2 ] || fail "bad port exited $rc, expected 2"
grep -q '\-\-port must be a number' "${workdir}/err.txt" || fail "bad port message missing"

# 5. A single quote in --exec exits 2 rather than rendering a broken unit.
set +e
run --port 8787 --exec "run 'oops'" > /dev/null 2> "${workdir}/err.txt"
rc=$?
set -e
[ "$rc" -eq 2 ] || fail "quoted --exec exited $rc, expected 2"
grep -q 'single quote' "${workdir}/err.txt" || fail "quote rejection message missing"

# 6. --dry-run writes no unit and shows the rendered unit.
: > "$MOCK_LOG"
run --port 8787 --exec "scripts/run.sh serve --port 8787" \
  --workdir "$workdir" --requires-mount "$workdir" --path /usr/bin --dry-run \
  > "${workdir}/dry.txt" || fail "--dry-run did not exit 0"
[ -z "$(ls -A "${workdir}/units")" ] || fail "--dry-run wrote a unit file"
grep -q 'ExecStart=/bin/sh -lc' "${workdir}/dry.txt" || fail "dry run lacks ExecStart"
grep -q 'Environment=PATH=/usr/bin:/usr/local/sbin' "${workdir}/dry.txt" || fail "--path not rendered"
grep -q 'RequiresMountsFor=' "${workdir}/dry.txt" || fail "--requires-mount not rendered"
grep -q 'would run: systemctl --user enable --now' "${workdir}/dry.txt" || fail "dry run lacks enable step"

# 7. Install writes the unit, enables it and reports success when the port answers.
: > "$MOCK_LOG"
MOCK_ENABLED=enabled MOCK_ACTIVE=active \
  run --port 8787 --exec "scripts/run.sh serve --port 8787" \
  --workdir "$workdir" --path /usr/bin > "${workdir}/install.txt" \
  || fail "install did not exit 0"
unit="${workdir}/units/tailscale-serve-backend-8787.service"
[ -f "$unit" ] || fail "install did not write $unit"
grep -q '[Install]' "$unit" || fail "unit lacks an [Install] section"
grep -q 'WantedBy=default.target' "$unit" || fail "unit is not enabled into default.target"
grep -q 'Restart=always' "$unit" || fail "unit does not restart"
grep -q 'systemctl --user enable --now tailscale-serve-backend-8787.service' "$MOCK_LOG" \
  || fail "enable --now was not called"

# 8. --plain output carries no emoji glyphs.
run --port 8787 --exec "scripts/run.sh serve --port 8787" --workdir "$workdir" \
  --plain > "${workdir}/plain.txt" || fail "--plain install did not exit 0"
if grep -qE '✅|⚠️|❌|➜' "${workdir}/plain.txt"; then
  fail "--plain output leaked an emoji glyph"
fi

# 9. --status --json parses and exits 0 for a healthy supervised backend.
run --port 8787 --status --json > "${workdir}/status.json" || fail "--status exited non-zero when healthy"
python3 - "${workdir}/status.json" <<'EOF' || fail "--status --json did not parse"
import json, sys
data = json.load(open(sys.argv[1]))
assert data["unit"] == "tailscale-serve-backend-8787.service", data
assert data["active"] == "active", data
assert data["listening"] is True, data
EOF

# 10. A dead backend makes --status exit 3 instead of claiming health.
set +e
MOCK_ACTIVE=inactive MOCK_NO_LISTENER=1 \
  run --port 8787 --status --json > "${workdir}/dead.json"
rc=$?
set -e
[ "$rc" -eq 3 ] || fail "dead backend exited $rc, expected 3"
python3 - "${workdir}/dead.json" <<'EOF' || fail "dead status json did not parse"
import json, sys
data = json.load(open(sys.argv[1]))
assert data["active"] == "inactive", data
assert data["listening"] is False, data
EOF

# 11. A foreign listener blocks install unless --replace is given.
rm -f "$MOCK_STRAY_CLEARED" "$MOCK_UNIT_STARTED"
set +e
MOCK_ACTIVE=inactive MOCK_NO_LISTENER=0 run --port 8787 --exec "scripts/run.sh serve --port 8787" \
  --workdir "$workdir" > /dev/null 2> "${workdir}/err.txt"
rc=$?
set -e
[ "$rc" -eq 3 ] || fail "occupied port exited $rc, expected 3"
grep -q 'rerun with --replace' "${workdir}/err.txt" || fail "occupied-port guidance missing"

# 11b. --replace stops the stray pid and then installs cleanly.
: > "$MOCK_LOG"
rm -f "$MOCK_STRAY_CLEARED" "$MOCK_UNIT_STARTED"
MOCK_ACTIVE=inactive MOCK_ENABLED=enabled \
  run --port 8787 --exec "scripts/run.sh serve --port 8787" \
  --workdir "$workdir" --path /usr/bin --replace > /dev/null 2> "${workdir}/err.txt" \
  || { cat "${workdir}/err.txt" >&2; fail "--replace install did not exit 0"; }
grep -q 'kill 4242' "$MOCK_LOG" || fail "--replace did not stop the stray pid"
[ -f "$unit" ] || fail "--replace install wrote no unit"

# 12. --uninstall removes the unit file.
run --port 8787 --uninstall > /dev/null || fail "--uninstall did not exit 0"
[ ! -f "$unit" ] || fail "--uninstall left $unit in place"

printf 'PASS: 13 tailscale-serve-supervise scenarios\n'
