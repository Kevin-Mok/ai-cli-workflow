#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_path="${repo_root}/scripts/executable_update-vesktop.sh"

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

mockbin="${tmpdir}/mockbin"
state_file="${tmpdir}/state.txt"
log_file="${tmpdir}/commands.log"

mkdir -p "$mockbin"
printf '1.6.2\n' > "$state_file"
: > "$log_file"

cat > "${mockbin}/dpkg-query" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cat "$TEST_STATE"
EOF

cat > "${mockbin}/curl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf 'curl %s\n' "$*" >> "$TEST_LOG"
if [ "${1:-}" = "-fsSIL" ]; then
  cat <<HEADERS
HTTP/2 302
location: https://github.com/Vencord/Vesktop/releases/download/v1.6.8/vesktop_1.6.8_amd64.deb
HEADERS
  exit 0
fi

output_file=""
while [ $# -gt 0 ]; do
  if [ "$1" = "-o" ]; then
    shift
    output_file="$1"
  fi
  shift
done
printf 'fake deb\n' > "$output_file"
EOF

cat > "${mockbin}/dpkg-deb" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf '1.6.8\n'
EOF

cat > "${mockbin}/apt-get" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf 'apt-get %s\n' "$*" >> "$TEST_LOG"
if [ "${1:-}" = "install" ]; then
  printf '1.6.8\n' > "$TEST_STATE"
fi
EOF

chmod +x "${mockbin}/dpkg-query" "${mockbin}/curl" "${mockbin}/dpkg-deb" "${mockbin}/apt-get"

run_script() {
  TEST_STATE="$state_file" \
  TEST_LOG="$log_file" \
  UPDATE_VESKTOP_ASSUME_ROOT=1 \
  UPDATE_VESKTOP_DPKG_QUERY="${mockbin}/dpkg-query" \
  UPDATE_VESKTOP_CURL="${mockbin}/curl" \
  UPDATE_VESKTOP_DPKG_DEB="${mockbin}/dpkg-deb" \
  UPDATE_VESKTOP_APT_GET="${mockbin}/apt-get" \
  bash "$script_path" "$@"
}

if ! help_output="$(run_script --help 2>&1)"; then
  printf 'expected help command to succeed for %s\n' "$script_path" >&2
  exit 1
fi

printf '%s\n' "$help_output" | grep -Fq "Usage:"
printf '%s\n' "$help_output" | grep -Fq "executable_update-vesktop.sh"
printf '%s\n' "$help_output" | grep -Fq -- "--check"

check_output="$(run_script --check)"
printf '%s\n' "$check_output" | grep -Fq "Installed: 1.6.2"
printf '%s\n' "$check_output" | grep -Fq "Latest: 1.6.8"
grep -Fq "curl -fsSIL" "$log_file"

run_script
grep -Fq "curl -fsSL -o" "$log_file"
grep -Fq "apt-get install -y " "$log_file"

printf '1.6.8\n' > "$state_file"
: > "$log_file"
up_to_date_output="$(run_script)"
printf '%s\n' "$up_to_date_output" | grep -Fq "Vesktop is already up to date."
if grep -Eq 'curl -fsSL -o|apt-get install' "$log_file"; then
  printf 'Expected an up-to-date check to skip download and install\n' >&2
  exit 1
fi

launcher="${repo_root}/dot_local/bin/executable_vesktop"
if [ ! -x "$launcher" ]; then
  printf 'Expected an executable Vesktop prelaunch wrapper at %s\n' "$launcher" >&2
  exit 1
fi
test_home="${tmpdir}/home directory"
mkdir -p "$test_home/scripts"
cat > "$test_home/scripts/update-vesktop.sh" <<'SH'
#!/bin/sh
printf 'update <%s>\n' "$SUDO_ASKPASS"
exit "$TEST_UPDATE_STATUS"
SH
chmod +x "$test_home/scripts/update-vesktop.sh"

for update_status in 0 1; do
  actual="$(
    HOME="$test_home" TEST_UPDATE_STATUS="$update_status" bash -c '
      exec() { printf "launch <%s>\n" "$@"; }
      source "$1" "discord://channels/123" "--example=value with spaces"
    ' bash "$launcher" 2>"$tmpdir/launcher.stderr"
  )"
  expected="$(printf 'update <%s>\n' "$test_home/.local/libexec/vesktop-askpass"
    printf 'launch <%s>\n' /usr/bin/vesktop discord://channels/123 "--example=value with spaces")"
  if [ "$actual" != "$expected" ]; then
    printf 'Expected updater to finish before launcher passes both arguments to Vesktop\n' >&2
    exit 1
  fi
  if [ "$update_status" -ne 0 ]; then
    grep -Fq 'Opening the installed version' "$tmpdir/launcher.stderr"
  fi
done

if [ "$EUID" -ne 0 ]; then
  cat > "$mockbin/sudo" <<'SH'
#!/bin/sh
printf 'sudo <%s> <%s> <%s>\n' "$1" "$2" "$SUDO_ASKPASS" >> "$TEST_LOG"
SH
  chmod +x "$mockbin/sudo"
  printf '1.6.2\n' > "$state_file"
  : > "$log_file"
  (
    export PATH="$mockbin:$PATH" SUDO_ASKPASS="$test_home/.local/libexec/vesktop-askpass"
    export TEST_STATE="$state_file" TEST_LOG="$log_file" UPDATE_VESKTOP_ASSUME_ROOT=0
    export UPDATE_VESKTOP_DPKG_QUERY="$mockbin/dpkg-query" UPDATE_VESKTOP_CURL="$mockbin/curl"
    bash "$script_path" </dev/null
  )
  grep -Fxq "sudo <-A> <$script_path> <$test_home/.local/libexec/vesktop-askpass>" "$log_file"
fi
