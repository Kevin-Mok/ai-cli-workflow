#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script_path="${repo_root}/scripts/executable_setup-termux-mosh.sh"

test -f "$script_path"
bash -n "$script_path"

if ! output="$("$script_path" --help 2>&1)"; then
  printf 'expected help command to succeed for %s\n' "$script_path" >&2
  exit 1
fi

printf '%s\n' "$output" | grep -Fq 'Usage:'
printf '%s\n' "$output" | grep -Fq 'executable_setup-termux-mosh.sh'
printf '%s\n' "$output" | grep -Fq -- '--host HOST'
printf '%s\n' "$output" | grep -Fq -- '--user USER'
printf '%s\n' "$output" | grep -Fq -- '--ssh-port PORT'
printf '%s\n' "$output" | grep -Fq -- '--mosh-port'
printf '%s\n' "$output" | grep -Fq 'mosh, OpenSSH, and rsync'

temp_root="$(mktemp -d)"
trap 'rm -rf "$temp_root"' EXIT
stub_bin="${temp_root}/bin"
mkdir -p "$stub_bin"
cat > "${stub_bin}/pkg" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
chmod +x "${stub_bin}/pkg"

run_bootstrap() {
  local home_dir="$1"
  shift
  HOME="$home_dir" PATH="${stub_bin}:${PATH}" \
    "$script_path" --host 192.0.2.10 --user kevin --ssh-port 22229 "$@"
}

default_home="${temp_root}/default-home"
mkdir -p "$default_home"
run_bootstrap "$default_home" >/dev/null
if ! grep -Fqx "exec mosh 'pc-remote' \"\$@\"" "${default_home}/.local/bin/pc-mosh"; then
  printf 'expected default pc-mosh helper to omit --port\n' >&2
  exit 1
fi

single_home="${temp_root}/single-home"
mkdir -p "$single_home"
run_bootstrap "$single_home" --mosh-port 60001 >/dev/null
if ! grep -Fqx "exec mosh --port=60001 'pc-remote' \"\$@\"" "${single_home}/.local/bin/pc-mosh"; then
  printf 'expected pc-mosh helper to pass --port=60001\n' >&2
  exit 1
fi

if run_bootstrap "$single_home" --mosh-port 70000 >/dev/null 2>&1; then
  printf 'expected invalid --mosh-port to fail\n' >&2
  exit 1
fi
