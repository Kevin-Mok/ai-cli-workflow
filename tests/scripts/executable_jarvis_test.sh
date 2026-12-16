#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script_path="${repo_root}/dot_local/bin/executable_jarvis"
filter_src="${repo_root}/dot_local/share/jarvis/privacy-filter.py"

fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT

bin_dir="${fixture}/bin"
home_dir="${fixture}/home"
config_dir="${fixture}/config"
state_dir="${fixture}/state"
share_dir="${fixture}/share/jarvis"
mkdir -p "$bin_dir" "$home_dir" "$config_dir" "$state_dir" "$share_dir/node_modules"
cp "$filter_src" "$share_dir/privacy-filter.py"
: > "$share_dir/bridge.ts"

cat > "${bin_dir}/curl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_CURL_LOG}"
cat >> "${FAKE_CURL_STDIN}"
EOF

cat > "${bin_dir}/systemctl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_SYSTEMCTL_LOG}"
if [[ "${1:-}" == "--user" && "${2:-}" == "is-active" ]]; then
  printf 'active\n'
fi
EOF

cat > "${bin_dir}/bun" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_BUN_LOG}"
EOF

cat > "${bin_dir}/pgrep" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_PGREP_LOG}"
if [[ -n "${FAKE_PGREP_PID:-}" ]]; then
  if [[ -z "${FAKE_PGREP_CMDLINE:-}" ]] || [[ "${FAKE_PGREP_CMDLINE}" =~ ${!#} ]]; then
    printf '%s\n' "${FAKE_PGREP_PID}"
    exit 0
  fi
fi
exit "${FAKE_PGREP_RC:-1}"
EOF

chmod +x "${bin_dir}/curl" "${bin_dir}/systemctl" "${bin_dir}/bun" "${bin_dir}/pgrep"

cat > "${config_dir}/webhooks.env" <<'EOF'
# test webhooks
JARVIS_WEBHOOK_QUOTA=https://discord.com/api/webhooks/111/aaa
JARVIS_WEBHOOK_PR_READY=https://discord.com/api/webhooks/222/bbb
EOF
printf '{"owner":"42","channels":["99"]}\n' > "${config_dir}/access.json"
printf 'DISCORD_BOT_TOKEN=fake-token-for-tests\n' > "${config_dir}/.env"
chmod 600 "${config_dir}/.env"

run_jarvis() {
  HOME="$home_dir" \
  JARVIS_CONFIG_DIR="$config_dir" \
  JARVIS_STATE_DIR="$state_dir" \
  JARVIS_HOME="$share_dir" \
  JARVIS_LEGACY_ENV="${JARVIS_LEGACY_ENV:-${fixture}/legacy-absent.env}" \
  FAKE_CURL_LOG="${fixture}/curl.log" \
  FAKE_CURL_STDIN="${fixture}/curl.stdin" \
  FAKE_SYSTEMCTL_LOG="${fixture}/systemctl.log" \
  FAKE_BUN_LOG="${fixture}/bun.log" \
  FAKE_PGREP_LOG="${fixture}/pgrep.log" \
  JARVIS_PROC_ROOT="${JARVIS_PROC_ROOT:-${fixture}/proc}" \
  PATH="${bin_dir}:$PATH" \
  "$script_path" "$@"
}

failures=0
pass() { printf 'PASS: %s\n' "$1"; }
fail() { printf 'FAIL: %s\n' "$1" >&2; failures=$((failures + 1)); }

reset_logs() {
  rm -f "${fixture}/curl.log" "${fixture}/curl.stdin" \
    "${fixture}/systemctl.log" "${fixture}/bun.log" "${fixture}/pgrep.log"
}

# 1. post sends JSON with the text to the right webhook URL
reset_logs
if printf 'hello from quota\n' | run_jarvis post quota > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  grep -Fq 'https://discord.com/api/webhooks/111/aaa' "${fixture}/curl.log" &&
  grep -Fq -- '--data-binary @-' "${fixture}/curl.log" &&
  grep -Fq 'Content-Type: application/json' "${fixture}/curl.log" &&
  jq -e '.content == "hello from quota"' "${fixture}/curl.stdin" >/dev/null; then
  pass "post sends JSON to right webhook URL"
else
  fail "post sends JSON to right webhook URL (rc=$rc)"
fi

# 2. post blocked by privacy filter exits 4 and never calls curl
reset_logs
if printf 'DISCORD_BOT_TOKEN=abc\n' | run_jarvis post quota > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 4 ]] && [[ ! -e "${fixture}/curl.log" ]] &&
  grep -Fq 'blocked by privacy filter' "${fixture}/err"; then
  pass "post blocks secrets with exit 4 and no curl call"
else
  fail "post blocks secrets with exit 4 and no curl call (rc=$rc)"
fi

# 3. missing key exits non-zero with a clear error
reset_logs
if printf 'hello\n' | run_jarvis post nosuchkey > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -ne 0 ]] && grep -Fq "no webhook for key 'nosuchkey'" "${fixture}/err" &&
  [[ ! -e "${fixture}/curl.log" ]]; then
  pass "unknown webhook key exits non-zero with clear error"
else
  fail "unknown webhook key exits non-zero with clear error (rc=$rc)"
fi

reset_logs
if run_jarvis post < /dev/null > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -ne 0 ]] && [[ -s "${fixture}/err" ]]; then
  pass "missing key argument exits non-zero with clear error"
else
  fail "missing key argument exits non-zero with clear error (rc=$rc)"
fi

# 4. --ping includes <@owner> and allowed_mentions
reset_logs
if printf 'ping text\n' | run_jarvis post quota --ping > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  jq -e '.content == "<@42> ping text" and .allowed_mentions.users == ["42"]' \
    "${fixture}/curl.stdin" >/dev/null; then
  pass "post --ping prefixes owner mention"
else
  fail "post --ping prefixes owner mention (rc=$rc)"
fi

# 5. bridge exits 3 when legacy plugin runs with cmdline "bun server.ts"
#    (detected via cwd ending in /plugins/fm-discord), and never calls bun
reset_logs
proc_dir="${fixture}/proc"
legacy_cwd="${fixture}/plugins/fm-discord"
mkdir -p "${proc_dir}/4242" "$legacy_cwd"
ln -s "$legacy_cwd" "${proc_dir}/4242/cwd"
printf 'bun\0server.ts\0' > "${proc_dir}/4242/cmdline"
if FAKE_PGREP_PID=4242 FAKE_PGREP_CMDLINE='bun server.ts' run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 3 ]] && [[ ! -e "${fixture}/bun.log" ]]; then
  pass "bridge refuses while legacy plugin runs (exit 3)"
else
  fail "bridge refuses while legacy plugin runs (rc=$rc)"
fi

# 5b. a bun server.ts with an unrelated cwd does not block the bridge
reset_logs
other_cwd="${fixture}/work/other-project"
mkdir -p "${proc_dir}/4243" "$other_cwd"
ln -s "$other_cwd" "${proc_dir}/4243/cwd"
printf 'bun\0server.ts\0' > "${proc_dir}/4243/cmdline"
if FAKE_PGREP_PID=4243 FAKE_PGREP_CMDLINE='bun server.ts' run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && [[ -e "${fixture}/bun.log" ]]; then
  pass "unrelated bun server.ts does not block bridge"
else
  fail "unrelated bun server.ts does not block bridge (rc=$rc)"
fi

# 5c. a cmdline mentioning fm-discord also blocks the bridge
reset_logs
mkdir -p "${proc_dir}/4244"
ln -s "$other_cwd" "${proc_dir}/4244/cwd"
printf 'bun\0server.ts\0--plugin=fm-discord\0' > "${proc_dir}/4244/cmdline"
if FAKE_PGREP_PID=4244 FAKE_PGREP_CMDLINE='bun server.ts --plugin=fm-discord' \
  run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 3 ]] && [[ ! -e "${fixture}/bun.log" ]]; then
  pass "bridge refuses when cmdline contains fm-discord (exit 3)"
else
  fail "bridge refuses when cmdline contains fm-discord (rc=$rc)"
fi

# 6. token copy creates a 0600 .env containing only the token line
reset_logs
rm -f "${config_dir}/.env"
legacy_env="${fixture}/legacy.env"
printf '# legacy\nDISCORD_BOT_TOKEN=fake-token-copy-123\nOTHER=ignored\n' > "$legacy_env"
if JARVIS_LEGACY_ENV="$legacy_env" FAKE_PGREP_RC=1 run_jarvis setup --dry-run \
  > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
perm="$(stat -c '%a' "${config_dir}/.env" 2>/dev/null || true)"
lines="$(wc -l < "${config_dir}/.env" 2>/dev/null || true)"
if [[ $rc -eq 0 && "$perm" == "600" && "$lines" == "1" ]] &&
  [[ "$(cat "${config_dir}/.env")" == "DISCORD_BOT_TOKEN=fake-token-copy-123" ]] &&
  ! grep -Fq 'fake-token-copy-123' "${fixture}/out" "${fixture}/err"; then
  pass "token copy creates 0600 .env with only token line"
else
  fail "token copy creates 0600 .env with only token line (rc=$rc perm=$perm lines=$lines)"
fi

if [[ $failures -gt 0 ]]; then
  printf '%d test(s) failed\n' "$failures" >&2
  exit 1
fi
printf 'all jarvis launcher tests passed\n'
