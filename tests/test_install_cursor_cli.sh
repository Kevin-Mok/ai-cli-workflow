#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_path="${repo_root}/scripts/executable_install-cursor-cli"

if [ ! -x "$script_path" ]; then
  printf 'installer is missing or not executable: %s\n' "$script_path" >&2
  exit 1
fi

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

mockbin="${tmpdir}/mockbin"
home_dir="${tmpdir}/home"
log_file="${tmpdir}/commands.log"
mkdir -p "$mockbin" "$home_dir/local-bin"
: > "$log_file"

cat > "${mockbin}/curl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

output=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --output|-o)
      output="$2"
      shift 2
      ;;
    --fail|--silent|--show-error|--location)
      shift
      ;;
    --retry)
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done
printf 'curl output=%s\n' "$output" >> "$TEST_LOG"
cat > "$output" <<'INSTALLER'
#!/usr/bin/env bash
set -euo pipefail
printf 'installer args=%s\n' "$*" >> "$TEST_LOG"
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/grok" <<'GROK'
#!/usr/bin/env bash
if [ "${1:-}" = "--version" ]; then
  printf '2.0.13\n'
elif [ "${1:-}" = "login" ]; then
  printf 'login %s\n' "$*" >> "$TEST_LOG"
fi
GROK
chmod +x "$HOME/.local/bin/grok"
INSTALLER
EOF

chmod +x "${mockbin}/curl"

run_script() {
  HOME="$home_dir" \
  PATH="${mockbin}:${PATH}" \
  TEST_LOG="$log_file" \
  bash "$script_path" "$@"
}

assert_contains() {
  local needle="$1"
  local file="$2"

  if ! grep -Fq -- "$needle" "$file"; then
    printf 'expected to find %s in %s\n' "$needle" "$file" >&2
    return 1
  fi
}

# Help honors decorated and plain modes.
normal_help="$(CLI_PLAIN=0 run_script --help)"
plain_help="$(CLI_PLAIN=1 run_script --help)"
if [[ "$normal_help" != *"📖"* ]]; then
  printf 'expected decorated help\n' >&2
  exit 1
fi
if [[ "$plain_help" == *"📖"* ]]; then
  printf 'plain help must not contain decoration\n' >&2
  exit 1
fi
if [ "${normal_help#📖 }" != "$plain_help" ]; then
  printf 'plain help text differs from decorated help\n' >&2
  exit 1
fi

# Dry run makes no network call.
: > "$log_file"
run_script --dry-run --version 2.0.13 --login >/dev/null
if [ -s "$log_file" ]; then
  printf 'dry run must not call curl or the installer\n' >&2
  exit 1
fi

# Install latest and verify version.
: > "$log_file"
run_script >/dev/null
assert_contains 'curl output=' "$log_file"
assert_contains 'installer args=' "$log_file"
if ! grep -Fq 'Installed: 2.0.13' <(run_script 2>&1); then
  printf 'expected installed version output\n' >&2
  exit 1
fi

# Version pin and login pass through in order.
: > "$log_file"
run_script --version 2.0.13 --login --device-auth >/dev/null
assert_contains 'installer args=2.0.13' "$log_file"
assert_contains 'login login --device-auth' "$log_file"

printf 'install-cursor-cli tests passed\n'
