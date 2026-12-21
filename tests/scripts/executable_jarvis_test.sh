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
url=""
for arg in "$@"; do
  case "$arg" in
    https://*) url="$arg" ;;
  esac
done
if [[ -n "${FAKE_CURL_FAIL_URL:-}" && "$url" == *"${FAKE_CURL_FAIL_URL}"* ]]; then
  exit 22
fi
if [[ "$*" == *--data-binary* ]]; then
  cat >> "${FAKE_CURL_STDIN}"
else
  printf '200'
fi
EOF

cat > "${bin_dir}/systemctl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_SYSTEMCTL_LOG}"
if [[ "${1:-}" == "--user" && "${2:-}" == "is-active" ]]; then
  state="${FAKE_SYSTEMCTL_STATE:-active}"
  printf '%s\n' "$state"
  [[ "$state" == "active" ]]
fi
EOF

cat > "${bin_dir}/journalctl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_JOURNALCTL_LOG}"
if [[ -n "${FAKE_JOURNALCTL_OUTPUT-}" ]]; then
  printf '%s\n' "$FAKE_JOURNALCTL_OUTPUT"
fi
EOF

cat > "${bin_dir}/bun" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "${FAKE_BUN_LOG}"
EOF

cat > "${bin_dir}/opencode" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF

cat > "${bin_dir}/claude" <<'EOF'
#!/usr/bin/env bash
exit 0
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

chmod +x "${bin_dir}/curl" "${bin_dir}/systemctl" "${bin_dir}/journalctl" \
  "${bin_dir}/bun" "${bin_dir}/opencode" "${bin_dir}/claude" "${bin_dir}/pgrep"

cat > "${config_dir}/webhooks.env" <<'EOF'
# test webhooks
JARVIS_WEBHOOK_QUOTA=https://discord.com/api/webhooks/111/aaa
JARVIS_WEBHOOK_PR_READY=https://discord.com/api/webhooks/222/bbb
JARVIS_WEBHOOK_HEALTH=https://discord.com/api/webhooks/333/ccc
EOF
printf '{"owner":"42","channels":["99"]}\n' > "${config_dir}/access.json"
printf 'DISCORD_BOT_TOKEN=fake-token-for-tests\n' > "${config_dir}/.env"
chmod 600 "${config_dir}/.env"
printf '999\n' > "${state_dir}/guild-id"
printf '{"pid":1,"updated_at":"%s","gateway_status":0,"ping_ms":10}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "${state_dir}/bridge-heartbeat.json"

run_jarvis() {
  HOME="$home_dir" \
  JARVIS_CONFIG_DIR="$config_dir" \
  JARVIS_STATE_DIR="$state_dir" \
  JARVIS_HOME="$share_dir" \
  JARVIS_LEGACY_ENV="${JARVIS_LEGACY_ENV:-${fixture}/legacy-absent.env}" \
  FAKE_CURL_LOG="${fixture}/curl.log" \
  FAKE_CURL_STDIN="${fixture}/curl.stdin" \
  FAKE_SYSTEMCTL_LOG="${fixture}/systemctl.log" \
  FAKE_JOURNALCTL_LOG="${fixture}/journalctl.log" \
  FAKE_JOURNALCTL_OUTPUT="${FAKE_JOURNALCTL_OUTPUT-jarvis bridge online}" \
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
    "${fixture}/systemctl.log" "${fixture}/journalctl.log" \
    "${fixture}/bun.log" "${fixture}/pgrep.log"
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

# 5d. bridge seeds state-home prompts with caveman and Discord output wiring
reset_logs
state_home="${state_dir}/home"
rm -rf "$state_home"
if run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 && -f "$state_home/AGENTS.md" && -f "$state_home/CLAUDE.md" ]] &&
  cmp -s "$state_home/AGENTS.md" "$state_home/CLAUDE.md" &&
  grep -Fq "Be brief." "$state_home/AGENTS.md" &&
  grep -Fq 'Load and follow the `caveman` skill' "$state_home/AGENTS.md" &&
  grep -Fq 'Follow the `discord-output` skill' "$state_home/AGENTS.md" &&
  grep -Fq 'keep code, commits, docs, and safety clarifications plain' "$state_home/AGENTS.md"; then
  pass "bridge seeds state-home prompts with caveman and discord-output wiring"
else
  fail "bridge seeds state-home prompts with caveman and discord-output wiring (rc=$rc)"
fi

# 5e. bridge upgrades the legacy state-home persona line
reset_logs
printf '%s\n' "You are Jarvis, Kevin's CTO assistant replying on Discord. Be brief." > "$state_home/AGENTS.md"
printf '%s\n' "You are Jarvis, Kevin's CTO assistant replying on Discord. Be brief." > "$state_home/CLAUDE.md"
if run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  grep -Fq 'Load and follow the `caveman` skill' "$state_home/AGENTS.md" &&
  grep -Fq 'Follow the `discord-output` skill' "$state_home/CLAUDE.md"; then
  pass "bridge upgrades the legacy state-home persona line"
else
  fail "bridge upgrades the legacy state-home persona line (rc=$rc)"
fi

# 5f. bridge leaves a custom state-home prompt untouched
reset_logs
printf '%s\n' 'custom state-home instructions' > "$state_home/AGENTS.md"
printf '%s\n' 'custom state-home instructions' > "$state_home/CLAUDE.md"
if run_jarvis bridge > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 && "$(cat "$state_home/AGENTS.md")" == 'custom state-home instructions' &&
  "$(cat "$state_home/CLAUDE.md")" == 'custom state-home instructions' ]]; then
  pass "bridge preserves a custom state-home prompt"
else
  fail "bridge preserves a custom state-home prompt (rc=$rc)"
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

# 7. help lists operator subcommands
reset_logs
if run_jarvis --help > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'doctor' "${fixture}/out" &&
  grep -Fq 'test [' "${fixture}/out" && grep -Fq 'logs' "${fixture}/out" &&
  grep -Fq 'sessions' "${fixture}/out" && grep -Fq 'approvals' "${fixture}/out" &&
  grep -Fq 'ping' "${fixture}/out"; then
  pass "help lists operator subcommands"
else
  fail "help lists operator subcommands (rc=$rc)"
fi

# 8. doctor passes on healthy fixture with --plain ASCII output and GET-only webhooks
reset_logs
if run_jarvis doctor --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'HEALTH CHECKS' "${fixture}/out" &&
  grep -Eq 'OK +token' "${fixture}/out" &&
  grep -Eq 'OK +access owner' "${fixture}/out" &&
  grep -Eq 'OK +guild' "${fixture}/out" &&
  grep -Eq 'OK +service' "${fixture}/out" &&
  grep -Eq 'OK +legacy plugin' "${fixture}/out" &&
  grep -Eq 'OK +bun' "${fixture}/out" &&
  grep -Eq 'OK +opencode' "${fixture}/out" &&
  grep -Eq 'OK +claude' "${fixture}/out" &&
  grep -Eq 'OK +privacy filter' "${fixture}/out" &&
  grep -Eq 'OK +webhook quota' "${fixture}/out" &&
  grep -Eq 'OK +webhook pr-ready' "${fixture}/out" &&
  grep -Eq 'OK +journal' "${fixture}/out" &&
  ! LC_ALL=C grep -qP '[^\x00-\x7F]' "${fixture}/out" &&
  grep -Fq 'https://discord.com/api/webhooks/111/aaa' "${fixture}/curl.log" &&
  grep -Fq 'https://discord.com/api/webhooks/222/bbb' "${fixture}/curl.log" &&
  ! grep -Fq -- '--data-binary' "${fixture}/curl.log" &&
  grep -Fq -- '--user -u jarvis-bridge.service' "${fixture}/journalctl.log"; then
  pass "doctor reports healthy fixture in plain ASCII with GET-only webhook checks"
else
  fail "doctor reports healthy fixture in plain ASCII with GET-only webhook checks (rc=$rc)"
fi

# 8b. doctor default output uses emoji and no ANSI when piped
reset_logs
if run_jarvis doctor > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq '🩺' "${fixture}/out" &&
  grep -Fq '🔎' "${fixture}/out" &&
  grep -Eq '^   STATUS CHECK +DETAIL$' "${fixture}/out" &&
  grep -Eq '^✅ OK +token +present, mode 0600$' "${fixture}/out" &&
  ! LC_ALL=C grep -q $'\033' "${fixture}/out"; then
  pass "doctor default output uses emoji and no ANSI when piped"
else
  fail "doctor default output uses emoji and no ANSI when piped (rc=$rc)"
fi

# 8c. doctor fails unhealthy checks and exits nonzero
reset_logs
mv "${state_dir}/guild-id" "${fixture}/guild-id.bak"
chmod 644 "${config_dir}/.env"
proc_dir="${fixture}/proc"
legacy_cwd="${fixture}/plugins/fm-discord"
mkdir -p "${proc_dir}/4242" "$legacy_cwd"
ln -s "$legacy_cwd" "${proc_dir}/4242/cwd"
printf 'bun\0server.ts\0' > "${proc_dir}/4242/cmdline"
if FAKE_SYSTEMCTL_STATE=inactive FAKE_JOURNALCTL_OUTPUT="" \
  FAKE_CURL_FAIL_URL=222 FAKE_PGREP_PID=4242 FAKE_PGREP_CMDLINE='bun server.ts' \
  run_jarvis doctor --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -ne 0 ]] && grep -Eq 'FAIL +token' "${fixture}/out" &&
  grep -Eq 'FAIL +guild' "${fixture}/out" &&
  grep -Eq 'FAIL +service' "${fixture}/out" &&
  grep -Eq 'FAIL +legacy plugin' "${fixture}/out" &&
  grep -Eq 'FAIL +webhook pr-ready' "${fixture}/out" &&
  grep -Eq 'FAIL +journal' "${fixture}/out" &&
  grep -Fq 'FAIL:' "${fixture}/out"; then
  pass "doctor fails unhealthy checks and exits nonzero"
else
  fail "doctor fails unhealthy checks and exits nonzero (rc=$rc)"
fi
mv "${fixture}/guild-id.bak" "${state_dir}/guild-id"
chmod 600 "${config_dir}/.env"

# 9. logs wraps journalctl and supports follow; rejects unknown args
reset_logs
if run_jarvis logs > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'jarvis bridge online' "${fixture}/out" &&
  grep -Fq -- '--user -u jarvis-bridge.service' "${fixture}/journalctl.log"; then
  pass "logs wraps journalctl for the bridge unit"
else
  fail "logs wraps journalctl for the bridge unit (rc=$rc)"
fi

reset_logs
if run_jarvis logs -f --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq -- '-f' "${fixture}/journalctl.log"; then
  pass "logs -f forwards follow mode"
else
  fail "logs -f forwards follow mode (rc=$rc)"
fi

reset_logs
if run_jarvis logs --bogus > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 2 ]] && [[ -s "${fixture}/err" ]] && [[ ! -e "${fixture}/journalctl.log" ]]; then
  pass "logs rejects unknown arguments with exit 2"
else
  fail "logs rejects unknown arguments with exit 2 (rc=$rc)"
fi

# 10. sessions lists entries and --reset removes one with 0600
cat > "${state_dir}/sessions.json" <<'EOF'
{
  "chat1": {"harness":"opencode","model":"opencode-go/deepseek-v4.1-flash","effort":"low","workdir":"/tmp/a","session_id":"ses_1"},
  "chat2": {"harness":"claude","model":"sonnet","effort":"medium","workdir":"/tmp/b","session_id":"ses_2"}
}
EOF
reset_logs
if run_jarvis sessions --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'CHAT' "${fixture}/out" &&
  grep -Fq 'chat1' "${fixture}/out" && grep -Fq 'ses_1' "${fixture}/out" &&
  grep -Fq 'chat2' "${fixture}/out" &&
  ! LC_ALL=C grep -qP '[^\x00-\x7F]' "${fixture}/out"; then
  pass "sessions lists state entries in plain ASCII table"
else
  fail "sessions lists state entries in plain ASCII table (rc=$rc)"
fi

reset_logs
if run_jarvis sessions > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq '🗂' "${fixture}/out" && grep -Fq 'chat1' "${fixture}/out"; then
  pass "sessions default output has emoji heading"
else
  fail "sessions default output has emoji heading (rc=$rc)"
fi

reset_logs
if run_jarvis sessions --reset chat1 --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
sessions_perm="$(stat -c '%a' "${state_dir}/sessions.json")"
if [[ $rc -eq 0 ]] &&
  ! jq -e 'has("chat1")' "${state_dir}/sessions.json" >/dev/null &&
  jq -e '.chat2.session_id == "ses_2"' "${state_dir}/sessions.json" >/dev/null &&
  [[ "$sessions_perm" == "600" ]] && grep -Fq 'chat1' "${fixture}/out" &&
  grep -Fq 'restart' "${fixture}/out"; then
  pass "sessions --reset removes chat, writes 0600, and warns to restart active bridge"
else
  fail "sessions --reset removes chat, writes 0600, and warns to restart active bridge (rc=$rc perm=$sessions_perm)"
fi

reset_logs
if run_jarvis sessions --reset mutating-typo --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -ne 0 ]] && grep -Fq 'no session' "${fixture}/err" &&
  jq -e '.chat2' "${state_dir}/sessions.json" >/dev/null; then
  pass "sessions --reset unknown chat exits nonzero without mutating"
else
  fail "sessions --reset unknown chat exits nonzero without mutating (rc=$rc)"
fi

# 11. approvals lists pending/used/expired with status
now_ms="$(date +%s%3N)"
old_ms="$((now_ms - 90000000))"
printf '{"aaa111":{"chat":"c1","prompt":"run tests","created":%s,"used":false},"bbb222":{"chat":"c2","prompt":"already done","created":%s,"used":true},"ccc333":{"chat":"c3","prompt":"old request","created":%s,"used":false}}\n' \
  "$now_ms" "$now_ms" "$old_ms" > "${state_dir}/approvals.json"
reset_logs
if run_jarvis approvals --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'aaa111' "${fixture}/out" &&
  grep -Eq 'pending' "${fixture}/out" && grep -Eq 'used' "${fixture}/out" &&
  grep -Eq 'expired' "${fixture}/out" && grep -Fq 'old request' "${fixture}/out" &&
  ! LC_ALL=C grep -qP '[^\x00-\x7F]' "${fixture}/out"; then
  pass "approvals lists pending, used, and expired entries in plain ASCII"
else
  fail "approvals lists pending, used, and expired entries in plain ASCII (rc=$rc)"
fi

reset_logs
if run_jarvis approvals > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq '🗳' "${fixture}/out"; then
  pass "approvals default output has emoji heading"
else
  fail "approvals default output has emoji heading (rc=$rc)"
fi

rm -f "${state_dir}/approvals.json"
reset_logs
if run_jarvis approvals --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fqi 'no approvals' "${fixture}/out"; then
  pass "approvals handles missing state file"
else
  fail "approvals handles missing state file (rc=$rc)"
fi

# 12. ping sends test line through post privacy/webhook path
reset_logs
if run_jarvis ping quota --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq 'https://discord.com/api/webhooks/111/aaa' "${fixture}/curl.log" &&
  grep -Fq -- '--data-binary @-' "${fixture}/curl.log" &&
  jq -e '.content | contains("jarvis ping test quota")' "${fixture}/curl.stdin" >/dev/null &&
  grep -Fqi 'ping' "${fixture}/out" &&
  ! LC_ALL=C grep -qP '[^\x00-\x7F]' "${fixture}/out"; then
  pass "ping sends test line to named webhook via post"
else
  fail "ping sends test line to named webhook via post (rc=$rc)"
fi

reset_logs
if run_jarvis ping > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 2 ]] && [[ -s "${fixture}/err" ]] && [[ ! -e "${fixture}/curl.log" ]]; then
  pass "ping without key exits 2 with usage"
else
  fail "ping without key exits 2 with usage (rc=$rc)"
fi

# 13. test forwards to probe module and validates harness
reset_logs
if run_jarvis test --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && [[ "$(cat "${fixture}/bun.log")" == "${share_dir}/probe.ts --plain" ]]; then
  pass "test forwards default probe args to bun"
else
  fail "test forwards default probe args to bun (rc=$rc log=$(cat "${fixture}/bun.log" 2>/dev/null))"
fi

reset_logs
if run_jarvis test claude --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && [[ "$(cat "${fixture}/bun.log")" == "${share_dir}/probe.ts claude --plain" ]]; then
  pass "test forwards claude harness to probe"
else
  fail "test forwards claude harness to probe (rc=$rc log=$(cat "${fixture}/bun.log" 2>/dev/null))"
fi

reset_logs
if run_jarvis test bogus > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 2 ]] && [[ -s "${fixture}/err" ]] && [[ ! -e "${fixture}/bun.log" ]]; then
  pass "test rejects unknown harness without calling bun"
else
  fail "test rejects unknown harness without calling bun (rc=$rc)"
fi

# 14. healthcheck stays silent when doctor passes
reset_logs
if run_jarvis healthcheck > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && ! grep -Fq -- '--data-binary' "${fixture}/curl.log" 2>/dev/null; then
  pass "healthcheck is silent when doctor passes"
else
  fail "healthcheck is silent when doctor passes (rc=$rc)"
fi

# 15. healthcheck posts FAIL lines to the health channel with an owner ping
reset_logs
if FAKE_SYSTEMCTL_STATE=inactive run_jarvis healthcheck > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 1 ]] && grep -Fq 'https://discord.com/api/webhooks/333/ccc' "${fixture}/curl.log" &&
  jq -e '.content | (contains("<@42>") and contains("health check failed") and contains("service"))' \
    "${fixture}/curl.stdin" >/dev/null &&
  ! jq -e '.content | contains("OK ")' "${fixture}/curl.stdin" >/dev/null; then
  pass "healthcheck posts failures to health webhook with owner ping"
else
  fail "healthcheck posts failures to health webhook with owner ping (rc=$rc)"
fi


# 16. users add validates input, writes 0600 atomically, upserts and preserves entries
users_path="${config_dir}/users.json"
rm -f "$users_path"
if run_jarvis users add 123456789012345678 Alex --notes "prefers short replies" --ping > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && [[ "$(stat -c '%a' "$users_path")" == "600" ]] &&
  jq -e '.users["123456789012345678"].name == "Alex" and .users["123456789012345678"].notes == "prefers short replies" and .reminder_ping_users == ["123456789012345678"]' "$users_path" >/dev/null; then
  pass "users add creates 0600 file with notes and ping"
else
  fail "users add creates 0600 file with notes and ping (rc=$rc)"
fi

if run_jarvis users add 123456789012345678 Alexander > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  jq -e '.users["123456789012345678"].name == "Alexander" and .users["123456789012345678"].notes == "prefers short replies"' "$users_path" >/dev/null; then
  pass "users add upserts name and preserves notes"
else
  fail "users add upserts name and preserves notes (rc=$rc)"
fi

if run_jarvis users add 223456789012345678 Sam > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  jq -e '(.users | length) == 2 and .users["123456789012345678"].name == "Alexander" and .users["223456789012345678"].name == "Sam"' "$users_path" >/dev/null; then
  pass "users add keeps other entries"
else
  fail "users add keeps other entries (rc=$rc)"
fi

for bad in "abc Alex" "1234 Alex" "123456789012345678 $(printf 'x%.0s' {1..33})"; do
  if run_jarvis users add $bad > "${fixture}/out" 2> "${fixture}/err"; then
    rc=0
  else
    rc=$?
  fi
  if [[ $rc -eq 2 ]] && [[ -s "${fixture}/err" ]]; then
    pass "users add rejects invalid input: ${bad:0:20}"
  else
    fail "users add rejects invalid input: ${bad:0:20} (rc=$rc)"
  fi
done

if run_jarvis users add 123456789012345678 Alex --notes "$(printf 'y%.0s' {1..121})" > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 2 ]] && [[ -s "${fixture}/err" ]]; then
  pass "users add rejects overlong notes"
else
  fail "users add rejects overlong notes (rc=$rc)"
fi

# 17. users list masks ids and shows notes/ping flag
if run_jarvis users list --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq '1234...5678' "${fixture}/out" &&
  grep -Fq '2234...5678' "${fixture}/out" &&
  grep -Fq 'Alexander' "${fixture}/out" &&
  grep -Fq 'prefers short replies' "${fixture}/out" &&
  ! grep -Fq '123456789012345678' "${fixture}/out" &&
  ! grep -Fq '223456789012345678' "${fixture}/out"; then
  pass "users list masks ids and shows entries"
else
  fail "users list masks ids and shows entries (rc=$rc)"
fi

if run_jarvis users list > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Fq '👥' "${fixture}/out" && grep -Fq '1234...5678' "${fixture}/out"; then
  pass "users list default output has emoji heading"
else
  fail "users list default output has emoji heading (rc=$rc)"
fi

# 18. doctor reports users file and warns when missing or wrong mode
if run_jarvis doctor --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Eq 'OK +users +present, mode 0600' "${fixture}/out"; then
  pass "doctor reports valid users file"
else
  fail "doctor reports valid users file (rc=$rc)"
fi

chmod 644 "$users_path"
if run_jarvis doctor --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Eq 'WARN +users +mode 644, expected 0600' "${fixture}/out"; then
  pass "doctor warns on users file mode"
else
  fail "doctor warns on users file mode (rc=$rc)"
fi
rm -f "$users_path"
if run_jarvis doctor --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] && grep -Eq 'WARN +users +missing' "${fixture}/out"; then
  pass "doctor warns on missing users file"
else
  fail "doctor warns on missing users file (rc=$rc)"
fi

# 19. watchdog skips transient unit states without touching systemd or health webhook
reset_logs
if FAKE_SYSTEMCTL_STATE=deactivating run_jarvis watchdog --plain > "${fixture}/out" 2> "${fixture}/err"; then
  rc=0
else
  rc=$?
fi
if [[ $rc -eq 0 ]] &&
  grep -Eq '^transient +unit is deactivating; skipping' "${fixture}/out" &&
  ! grep -Eq -- ' (start|restart)( |$)' "${fixture}/systemctl.log" &&
  [[ ! -s "${fixture}/curl.stdin" ]]; then
  pass "watchdog skips transient unit state"
else
  fail "watchdog skips transient unit state (rc=$rc)"
fi

if [[ $failures -gt 0 ]]; then
  printf '%d test(s) failed\n' "$failures" >&2
  exit 1
fi
printf 'all jarvis launcher tests passed\n'
