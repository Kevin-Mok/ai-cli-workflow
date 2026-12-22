#!/usr/bin/env bash
# Mocked regression suite for scripts/executable_install-ethernet-watchdog.
# Uses a temporary unit directory and mocked systemctl/journalctl, so it never
# installs or restarts anything on the live machine.

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
installer="${repo_root}/scripts/executable_install-ethernet-watchdog"
watchdog="${repo_root}/scripts/executable_ethernet-watchdog"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

[[ -x "$installer" ]] || fail "installer is missing or not executable: $installer"
[[ -x "$watchdog" ]] || fail "watchdog is missing or not executable: $watchdog"

workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT
export MOCK_LOG="${workdir}/commands.log"
mkdir -p "${workdir}/bin" "${workdir}/units"

export PATH="${workdir}/bin:${PATH}"
export ETHERNET_WATCHDOG_INSTALL_DIR="${workdir}/units"
export ETHERNET_WATCHDOG_ALLOW_NONROOT=1
export ETHERNET_WATCHDOG_STATE_DIR="${workdir}/state"

cat > "${workdir}/bin/systemctl" <<'EOF'
#!/usr/bin/env bash
printf 'systemctl %s\n' "$*" >> "$MOCK_LOG"
if [[ "${1:-}" == "is-active" ]]; then
  printf 'active\n'
fi
exit 0
EOF

cat > "${workdir}/bin/journalctl" <<'EOF'
#!/usr/bin/env bash
printf 'journalctl %s\n' "$*" >> "$MOCK_LOG"
exit 0
EOF

chmod +x "${workdir}/bin/"*

run_installer() {
  : > "$MOCK_LOG"
  set +e
  INSTALLER_OUTPUT="$("$installer" "$@" 2>&1)"
  INSTALLER_STATUS=$?
  set -e
}

expect_status() {
  [[ "$INSTALLER_STATUS" == "$1" ]] || fail "expected exit $1, got ${INSTALLER_STATUS}: ${INSTALLER_OUTPUT}"
}

# 1. --dry-run prints units without writing or changing systemd state.
run_installer --dry-run
expect_status 0
[[ -z "$(ls -A "$ETHERNET_WATCHDOG_INSTALL_DIR")" ]] || fail "dry run wrote unit files"
grep -Fq "OnUnitActiveSec=30s" <<<"$INSTALLER_OUTPUT" || fail "dry run timer period missing: $INSTALLER_OUTPUT"
grep -Fq "ExecStart=" <<<"$INSTALLER_OUTPUT" || fail "dry run service command missing"
[[ ! -s "$MOCK_LOG" ]] || fail "dry run touched systemctl: $(cat "$MOCK_LOG")"

# 2. Install writes both units, reloads and enables the timer.
run_installer --install
expect_status 0
[[ -f "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" ]] || fail "service unit not written"
[[ -f "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.timer" ]] || fail "timer unit not written"
grep -Fq "User=root" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" || fail "service must run as root"
grep -Fq "ExecStart=" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" || fail "service ExecStart missing"
grep -Fq "/scripts/executable_ethernet-watchdog" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" || fail "service must run the repo watchdog"
grep -Fq "WantedBy=timers.target" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.timer" || fail "timer install target missing"
grep -Fq "systemctl daemon-reload" "$MOCK_LOG" || fail "daemon-reload not called: $(cat "$MOCK_LOG")"
grep -Fq "systemctl enable --now ethernet-watchdog.timer" "$MOCK_LOG" || fail "timer not enabled: $(cat "$MOCK_LOG")"

# 3. Custom connection and interval are rendered.
run_installer --install --connection custom-eth9 --interval 15
expect_status 0
grep -Fq "Environment=ETHERNET_WATCHDOG_CONNECTION=custom-eth9" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" || fail "connection override not rendered"
grep -Fq "OnUnitActiveSec=15s" "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.timer" || fail "interval override not rendered"

# 4. Invalid interval is rejected before any write.
run_installer --install --interval nonsense
expect_status 1
grep -Fq "positive integer" <<<"$INSTALLER_OUTPUT" || fail "bad interval should be rejected: $INSTALLER_OUTPUT"

# 5. Status reports without installing.
run_installer --status
expect_status 0
grep -Fq "ethernet-watchdog.timer" <<<"$INSTALLER_OUTPUT" || fail "status should name the timer"
grep -Fq "systemctl is-active ethernet-watchdog.timer" "$MOCK_LOG" || fail "status should query the timer"

# 6. Uninstall disables and removes the units.
run_installer --uninstall
expect_status 0
[[ ! -e "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.service" ]] || fail "service unit still present"
[[ ! -e "${ETHERNET_WATCHDOG_INSTALL_DIR}/ethernet-watchdog.timer" ]] || fail "timer unit still present"
grep -Fq "systemctl disable --now ethernet-watchdog.timer" "$MOCK_LOG" || fail "timer not disabled: $(cat "$MOCK_LOG")"

# 7. Deployed sibling layout resolves the live watchdog, not a source-only name.
deployed="${workdir}/deployed"
mkdir -p "$deployed"
cp "$installer" "${deployed}/install-ethernet-watchdog"
cp "$watchdog" "${deployed}/ethernet-watchdog"
chmod +x "${deployed}/install-ethernet-watchdog" "${deployed}/ethernet-watchdog"
set +e
DEPLOYED_OUTPUT="$("${deployed}/install-ethernet-watchdog" --dry-run 2>&1)"
DEPLOYED_STATUS=$?
set -e
[[ "$DEPLOYED_STATUS" == 0 ]] || fail "deployed installer failed: ${DEPLOYED_OUTPUT}"
grep -Fq "ExecStart=" <<<"$DEPLOYED_OUTPUT" || fail "deployed dry run missed ExecStart"
grep -Fq "${deployed}/ethernet-watchdog" <<<"$DEPLOYED_OUTPUT" || fail "deployed dry run did not use the sibling watchdog: ${DEPLOYED_OUTPUT}"

printf 'ethernet watchdog installer test passed (7 scenarios)\n'
