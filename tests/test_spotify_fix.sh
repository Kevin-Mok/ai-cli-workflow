#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_path="${repo_root}/scripts/executable_spotify-fix"

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

mockbin="${tmpdir}/mockbin"
mkdir -p "$mockbin"
std_file="${tmpdir}/std"
now_file="${tmpdir}/now"
call_log="${tmpdir}/calls.log"
kill_file="${tmpdir}/killed"
window_file="${tmpdir}/window"
printf '77594628\n' > "$window_file"
clean_log="${tmpdir}/clean.log"

printf '51\n' > "$std_file"
printf '1000\n' > "$now_file"
: > "$call_log"
: > "$clean_log"

fail() {
  echo "FAIL: $*" >&2
  echo "--- calls ---" >&2
  cat "$call_log" >&2 || true
  echo "--- clean ---" >&2
  cat "$clean_log" >&2 || true
  exit 1
}

cat > "${mockbin}/xdotool" <<'MOCK'
#!/usr/bin/env bash
case "${1:-}" in
  search) cat "$TEST_WINDOW_FILE" ;;
  getwindowname) printf '%s\n' "${MOCK_WINDOW_NAME:-Spotify Premium}" ;;
  *) exit 0 ;;
esac
MOCK

cat > "${mockbin}/xwininfo" <<'MOCK'
#!/usr/bin/env bash
cat <<INFO
  Absolute upper-left X:  10
  Absolute upper-left Y:  20
  Width: 100
  Height: 200
  Map State: IsViewable
INFO
MOCK

cat > "${mockbin}/import" <<'MOCK'
#!/usr/bin/env bash
printf 'import %s\n' "$*" >> "$TEST_CALL_LOG"
exit 0
MOCK

cat > "${mockbin}/identify" <<'MOCK'
#!/usr/bin/env bash
printf 'identify %s\n' "$*" >> "$TEST_CALL_LOG"
cat "$TEST_STD_FILE"
MOCK

cat > "${mockbin}/i3-msg" <<'MOCK'
#!/usr/bin/env bash
printf 'i3-msg %s\n' "$*" >> "$TEST_CALL_LOG"
exit 0
MOCK

cat > "${mockbin}/pgrep" <<'MOCK'
#!/usr/bin/env bash
printf 'pgrep %s\n' "$*" >> "$TEST_CALL_LOG"
[ "${MOCK_RUNNING:-1}" -eq 1 ] || exit 0
[ -e "${TEST_KILL_FILE}" ] && exit 0
printf '%s\n' 4242
exit 0
MOCK

cat > "${mockbin}/pkill" <<'MOCK'
#!/usr/bin/env bash
printf 'pkill %s\n' "$*" >> "$TEST_CALL_LOG"
: > "${TEST_KILL_FILE}"
exit 0
MOCK

cat > "${mockbin}/date" <<'MOCK'
#!/usr/bin/env bash
if [ "${1:-}" = "+%s" ]; then cat "$TEST_NOW_FILE"; else exec /usr/bin/date "$@"; fi
MOCK

cat > "${mockbin}/sleep" <<'MOCK'
#!/usr/bin/env bash
n="$(cat "$TEST_NOW_FILE")"
printf '%s\n' "$((n + 10))" > "$TEST_NOW_FILE"
exit 0
MOCK

cat > "${tmpdir}/spotify-clean" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$TEST_CLEAN_LOG"
# A successful relaunch paints the UI and creates the window.
case "${1:-}" in
  --clean-only) : ;;
  *)
    printf '77594628\n' > "$TEST_WINDOW_FILE"
    printf '52\n' > "$TEST_STD_FILE"
    ;;
esac
exit 0
MOCK

chmod +x "${mockbin}"/*
chmod +x "${tmpdir}/spotify-clean"

run_fix() {
  env -i \
    PATH="${mockbin}:/usr/local/bin:/usr/bin:/bin" \
    HOME="${tmpdir}/home" \
    DISPLAY=:99 \
    TEST_CALL_LOG="$call_log" \
    TEST_CLEAN_LOG="$clean_log" \
    TEST_STD_FILE="$std_file" \
    TEST_NOW_FILE="$now_file" \
    TEST_KILL_FILE="$kill_file" \
    TEST_WINDOW_FILE="$window_file" \
    SPOTIFY_CLEAN_BIN="${tmpdir}/spotify-clean" \
    SPOTIFY_CACHE_ROOT="${tmpdir}/cache" \
    ${EXTRA_ENV:-} \
    "$script_path" "$@"
}

# 1. help and argument contract
out="$(run_fix --help)"
head -1 <<<"$out" | grep -q '^Usage: spotify-fix' || fail "--help usage line"
run_fix --nope >/dev/null 2>"${tmpdir}/err" || true
grep -q 'unknown option --nope' "${tmpdir}/err" || fail "unknown flag not named"
run_fix --nope >/dev/null 2>&1 && fail "unknown flag exited 0"
run_fix --timeout abc >/dev/null 2>"${tmpdir}/err" || true
grep -q -- '--timeout' "${tmpdir}/err" || fail "bad timeout not named"

# 2. healthy window is only focused, never killed
: > "$call_log"
rm -f "$kill_file"
printf '51\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --check > "${tmpdir}/out" 2>/dev/null || fail "healthy --check exit"
grep -q 'healthy' "${tmpdir}/out" || fail "healthy --check message"
grep -q 'pkill' "$call_log" && fail "--check killed a process"

: > "$call_log"
rm -f "$kill_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix > "${tmpdir}/out" 2>/dev/null || fail "healthy fix exit"
grep -qi 'i3-msg \[class="(?i)\^spotify\$"\] focus' "$call_log" || fail "healthy fix did not focus"
grep -q 'pkill' "$call_log" && fail "healthy fix killed a process"

# 3. blank window: check is read-only, fix recovers and repaints
: > "$call_log"
rm -f "$kill_file"
printf '1.8\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --check >/dev/null 2>&1 && fail "blank --check exited 0"
grep -q 'pkill' "$call_log" && fail "blank --check killed a process"

: > "$call_log"
rm -f "$kill_file"
printf '1.8\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --timeout 60 > "${tmpdir}/out" 2>/dev/null || fail "recovery exit"
grep -q 'pkill' "$call_log" || fail "recovery did not kill"
grep -q -- '--clean-only' "$clean_log" || fail "recovery did not clean caches"
grep -q 'painted' "${tmpdir}/out" || fail "recovery did not repaint"
grep -q '52' <(grep -o 'paint_std=[0-9.]*' "${tmpdir}/out") || fail "recovered paint metric missing"

# 4. --dry-run never mutates
: > "$call_log"
rm -f "$kill_file"
printf '1.8\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --dry-run > "${tmpdir}/out" 2>/dev/null || fail "dry-run exit"
grep -q 'pkill' "$call_log" && fail "dry-run killed a process"
grep -q 'would' "${tmpdir}/out" || fail "dry-run did not describe the action"

# 5. --json parses and matches the exit code
rm -f "$kill_file"
printf '51\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --check --json > "${tmpdir}/out" 2>/dev/null || fail "json exit"
python3 - "${tmpdir}/out" <<'PY' || fail "json output did not parse"
import json, sys
d = json.load(open(sys.argv[1]))
assert set(d) == {"state", "window", "paint_std", "action", "message"}, d
assert d["state"] == "running" and d["action"] == "none", d
PY

# 6. glyph-free text output
rm -f "$kill_file"
EXTRA_ENV="MOCK_RUNNING=1" run_fix --plain > "${tmpdir}/out" 2>/dev/null || fail "plain exit"
python3 - "${tmpdir}/out" <<'PY' || fail "--plain emitted non-ASCII glyphs"
import sys
text = open(sys.argv[1], encoding="utf-8").read()
assert text.isascii(), text
PY

# 7. stopped app is launched, not killed
: > "$call_log"
rm -f "$kill_file"
: > "$window_file"
printf '51\n' > "$std_file"
EXTRA_ENV="MOCK_RUNNING=0" run_fix > "${tmpdir}/out" 2>/dev/null || fail "launch exit"
grep -q 'pkill' "$call_log" && fail "stopped app was killed"
grep -q 'launch' "${tmpdir}/out" || fail "stopped app not launched"

echo "PASS test_spotify_fix"
