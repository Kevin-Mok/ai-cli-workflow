#!/usr/bin/env bash
# Mocked regression suite for scripts/executable_ethernet-watchdog.
#
# Every command that could change the network is mocked, so this test never
# touches the live link. It pins: silent healthy passes, the verified wired
# down/up repair, escalation to device reconnect and NetworkManager restart,
# DNS-only repair, non-disruptive reconnect of an inactive wired profile,
# rate limiting, backoff after repeated failure, and the non-root guard.

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="${repo_root}/scripts/executable_ethernet-watchdog"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

[[ -f "$script" ]] || fail "missing watchdog script: $script"
[[ -x "$script" ]] || fail "watchdog script is not executable: $script"

workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT

export MOCK_NET="${workdir}/net"
export MOCK_STATE="${workdir}/state"
export MOCK_LOG="${workdir}/commands.log"
export PATH="${workdir}/bin:${PATH}"
mkdir -p "$MOCK_NET" "$MOCK_STATE" "${workdir}/bin"

cat > "${workdir}/bin/ping" <<'EOF'
#!/usr/bin/env bash
target="${*: -1}"
if [[ "$target" == "192.0.2.1" ]]; then
  [[ -e "$MOCK_NET/lan_down" ]] && exit 1
  exit 0
fi
[[ -e "$MOCK_NET/netdown" ]] && exit 1
exit 0
EOF

cat > "${workdir}/bin/ip" <<'EOF'
#!/usr/bin/env bash
if [[ "${1:-}" == "route" ]]; then
  printf 'default via 192.0.2.1 dev test-eth0 metric 100\n'
fi
exit 0
EOF

cat > "${workdir}/bin/nmcli" <<'EOF'
#!/usr/bin/env bash
# Read-only queries stay out of the command log so assertions only see
# network-changing commands.
if [[ "$*" == *"show"* ]]; then
  if [[ "$*" == *"GENERAL.DEVICES"* ]]; then
    printf 'test-eth0\n'
    exit 0
  fi
  [[ -e "$MOCK_NET/inactive" ]] || printf 'test-eth0\n'
  exit 0
fi
printf 'nmcli %s\n' "$*" >> "$MOCK_LOG"
case "${1:-} ${2:-}" in
  'connection down'|'connection up')
    [[ -e "$MOCK_NET/repair_fails" ]] || rm -f "$MOCK_NET/netdown"
    ;;
esac
exit 0
EOF

cat > "${workdir}/bin/getent" <<'EOF'
#!/usr/bin/env bash
if [[ "${1:-}" == "hosts" ]]; then
  [[ -e "$MOCK_NET/netdown" || -e "$MOCK_NET/dns_down" ]] && exit 2
  printf '203.0.113.53      www.google.com\n'
  exit 0
fi
exit 0
EOF

cat > "${workdir}/bin/resolvectl" <<'EOF'
#!/usr/bin/env bash
printf 'resolvectl %s\n' "$*" >> "$MOCK_LOG"
if [[ "$1" == "flush-caches" ]]; then
  [[ -e "$MOCK_NET/flush_fails" ]] || rm -f "$MOCK_NET/dns_down"
fi
exit 0
EOF

cat > "${workdir}/bin/systemctl" <<'EOF'
#!/usr/bin/env bash
printf 'systemctl %s\n' "$*" >> "$MOCK_LOG"
if [[ "${1:-}" == "restart" ]]; then
  case "${2:-}" in
    NetworkManager)
      [[ -e "$MOCK_NET/nm_restart_fails" ]] || rm -f "$MOCK_NET/netdown"
      ;;
    systemd-resolved)
      rm -f "$MOCK_NET/dns_down"
      ;;
  esac
fi
exit 0
EOF

cat > "${workdir}/bin/sudo" <<'EOF'
#!/usr/bin/env bash
printf 'mock sudo refuses non-interactive auth\n' >&2
exit 1
EOF

chmod +x "${workdir}/bin/"*

export ETHERNET_WATCHDOG_CONNECTION=test-eth0
export ETHERNET_WATCHDOG_TARGETS=198.51.100.9
export ETHERNET_WATCHDOG_DNS_NAME=www.google.com
export ETHERNET_WATCHDOG_GATEWAY=192.0.2.1
export ETHERNET_WATCHDOG_STATE_DIR="$MOCK_STATE"
export ETHERNET_WATCHDOG_VERIFY_TIMEOUT=1
export ETHERNET_WATCHDOG_MAX_ATTEMPTS=3
export ETHERNET_WATCHDOG_MIN_INTERVAL=0
export ETHERNET_WATCHDOG_BACKOFF_SECONDS=600
export ETHERNET_WATCHDOG_NIC_UP_INTERVAL="${NIC_UP_INTERVAL:-1800}"
export ETHERNET_WATCHDOG_ALLOW_NONROOT=1

run_watchdog() {
  : > "$MOCK_LOG"
  set +e
  WATCHDOG_OUTPUT="$("$script" "$@" 2>&1 </dev/null)"
  WATCHDOG_STATUS=$?
  set -e
}

reset_mocks() {
  rm -rf "$MOCK_NET" "$MOCK_STATE"
  mkdir -p "$MOCK_NET" "$MOCK_STATE"
}

expect_status() {
  [[ "$WATCHDOG_STATUS" == "$1" ]] || fail "expected exit $1, got ${WATCHDOG_STATUS}: ${WATCHDOG_OUTPUT}"
}

expect_log_contains() {
  grep -Fq -- "$1" "$MOCK_LOG" || fail "expected command log to contain '$1': $(cat "$MOCK_LOG")"
}

expect_log_absent() {
  if [[ -s "$MOCK_LOG" ]]; then
    fail "expected no network commands, got: $(cat "$MOCK_LOG")"
  fi
}

expect_state() {
  grep -Fq -- "$1" "$MOCK_STATE/state" 2>/dev/null ||
    fail "expected state to contain '$1': $(cat "$MOCK_STATE/state" 2>/dev/null || printf '<missing>')"
}

# 1. Healthy link stays silent and runs no network command.
reset_mocks
run_watchdog
expect_status 0
expect_log_absent
[[ -z "$WATCHDOG_OUTPUT" ]] || fail "healthy pass should be silent, got: $WATCHDOG_OUTPUT"

# 2. Total outage: wired down/up restores reachability.
reset_mocks
: > "$MOCK_NET/netdown"
run_watchdog
expect_status 0
expect_log_contains "nmcli connection down test-eth0"
expect_log_contains "nmcli connection up test-eth0"
expect_state "last_result=recovered-step1"
expect_state "failures=0"

# 3. A second healthy pass after recovery still bounces nothing.
run_watchdog
expect_status 0
expect_log_absent

# 4. Failing repair escalates across independent ticks and then backs off.
reset_mocks
: > "$MOCK_NET/netdown"
: > "$MOCK_NET/repair_fails"
: > "$MOCK_NET/nm_restart_fails"
run_watchdog
expect_status 1
expect_log_contains "nmcli connection down test-eth0"
expect_state "failures=1"
expect_state "last_result=still-down-step1"

run_watchdog
expect_status 1
expect_log_contains "nmcli device disconnect test-eth0"
expect_state "failures=2"
expect_state "last_result=still-down-step2"

run_watchdog
expect_status 1
expect_log_contains "systemctl restart NetworkManager"
expect_state "failures=3"
expect_state "last_result=still-down-step3"
expect_state "backoff_until="

# Backoff means a further tick logs but changes nothing.
run_watchdog
expect_status 1
expect_log_absent

# 5. NetworkManager restart recovers on the third rung.
reset_mocks
: > "$MOCK_NET/netdown"
: > "$MOCK_NET/repair_fails"
run_watchdog
run_watchdog
run_watchdog
expect_status 0
expect_log_contains "systemctl restart NetworkManager"
expect_state "last_result=recovered-step3"
expect_state "failures=0"

# 6. DNS-only failure repairs the resolver and never bounces the NIC.
reset_mocks
: > "$MOCK_NET/dns_down"
run_watchdog
expect_status 0
expect_log_contains "resolvectl flush-caches"
if grep -Fq "nmcli connection down" "$MOCK_LOG"; then
  fail "DNS-only failure must not bounce the wired connection: $(cat "$MOCK_LOG")"
fi

# 7. Wired profile inactive while Internet works: non-disruptive up, then cooldown.
reset_mocks
: > "$MOCK_NET/inactive"
run_watchdog
expect_status 0
expect_log_contains "nmcli connection up test-eth0"
if grep -Fq "connection down" "$MOCK_LOG"; then
  fail "an inactive wired profile must not be bounced: $(cat "$MOCK_LOG")"
fi
run_watchdog
expect_status 0
expect_log_absent

# 8. `--check` reports an outage without changing anything.
reset_mocks
: > "$MOCK_NET/netdown"
run_watchdog --check
expect_status 1
expect_log_absent

# 9. Non-root without non-interactive sudo refuses loudly.
if [[ "$(id -u)" -ne 0 ]]; then
  reset_mocks
  : > "$MOCK_NET/netdown"
  ETHERNET_WATCHDOG_ALLOW_NONROOT=0 run_watchdog
  expect_status 2
  grep -Fq "sudo" <<<"$WATCHDOG_OUTPUT" || fail "guard should mention sudo: $WATCHDOG_OUTPUT"
fi

# 10. The registered permanent fix delegates to this same watchdog.
fix_script="${repo_root}/dot_agents/skills/postmortem-memory-fix/scripts/executable_fix-ethernet-internet-dropout.sh"
[[ -x "$fix_script" ]] || fail "registered fix script is missing: $fix_script"
reset_mocks
if ! "$fix_script" --check >/dev/null 2>&1; then
  fail "registered fix should report a healthy link"
fi
reset_mocks
: > "$MOCK_NET/netdown"
if ETHERNET_WATCHDOG_ALLOW_NONROOT=1 "$fix_script" --check >/dev/null 2>&1; then
  fail "registered fix should report an outage"
fi

printf 'ethernet watchdog test passed (%s scenarios)\n' 10
