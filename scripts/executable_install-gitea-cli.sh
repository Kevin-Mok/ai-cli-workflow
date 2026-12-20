#!/usr/bin/env bash
# Install or update the Gitea CLI (`tea`) from official gitea.com releases.
#
# Usage:
#   ./scripts/executable_install-gitea-cli.sh [--version X.Y.Z] [--bin-dir DIR] [--dry-run] [--plain] [--json]
#
# Examples:
#   ./scripts/executable_install-gitea-cli.sh
#   ./scripts/executable_install-gitea-cli.sh --version 0.16.0
#   ./scripts/executable_install-gitea-cli.sh --dry-run --json
#
# Environment:
#   GITEA_CLI_VERSION  default version when --version is not passed (latest release if unset)
#   GITEA_CLI_BIN_DIR  default install directory when --bin-dir is not passed (~/.local/bin)

cli_emoji() {
  [ "${CLI_PLAIN:-0}" = 1 ] || printf '%s ' "$1"
}

info() { printf '%s%s\n' "$(cli_emoji 'ℹ️')" "$1" >&2; }
ok() { printf '%s%s\n' "$(cli_emoji '✅')" "$1" >&2; }

fail() {
  local message="$1"
  if [ "${json_output:-0}" = 1 ]; then
    printf '{"ok":false,"error":"%s"}\n' "${message//\"/\\\"}" >&2
  else
    printf '%sFAIL: %s\n' "$(cli_emoji '❌')" "$message" >&2
  fi
}

set -euo pipefail

release_api="https://gitea.com/api/v1/repos/gitea/tea/releases"
download_base="https://gitea.com/gitea/tea/releases/download"
version="${GITEA_CLI_VERSION:-}"
bin_dir="${GITEA_CLI_BIN_DIR:-${HOME}/.local/bin}"
dry_run=0
json_output=0

usage() {
  printf '%s' "$(cli_emoji '📖')"
  cat <<'USAGE'
Usage:
  ./scripts/executable_install-gitea-cli.sh [options]

What this script does:
  - Resolves the requested or latest Gitea CLI (`tea`) release
  - Detects OS and CPU architecture
  - Downloads the release binary and verifies its SHA-256 checksum
  - Installs it as `tea` in the target bin directory (default: ~/.local/bin)
  - Verifies `tea --version`

Options:
  --version X.Y.Z   Install a specific version (default: latest release)
  --bin-dir DIR     Install directory (default: $GITEA_CLI_BIN_DIR or ~/.local/bin)
  --dry-run         Print planned action without downloading or writing
  --plain           ASCII output instead of emojis
  --json            Print machine-readable result JSON
  -h, --help        Show this help

Environment overrides:
  GITEA_CLI_VERSION  same as --version
  GITEA_CLI_BIN_DIR  same as --bin-dir
USAGE
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --version)
      [ "$#" -ge 2 ] || { fail "--version needs a value like 0.16.0"; exit 2; }
      version="${2#v}"
      shift 2
      ;;
    --bin-dir)
      [ "$#" -ge 2 ] || { fail "--bin-dir needs a directory path"; exit 2; }
      bin_dir="$2"
      shift 2
      ;;
    --dry-run) dry_run=1; shift ;;
    --plain) CLI_PLAIN=1; shift ;;
    --json) json_output=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *)
      fail "Unknown option: $1"
      usage >&2
      exit 2
      ;;
  esac
done

if [ -n "$version" ] && [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]]; then
  fail "--version expects X.Y.Z (got: $version)"
  exit 2
fi

if [ -z "$bin_dir" ]; then
  fail "--bin-dir needs a directory path"
  exit 2
fi

if [ "$dry_run" = 0 ]; then
  for cmd in curl sha256sum; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
      fail "$cmd is required but missing"
      exit 1
    fi
  done
fi

if ! command -v curl >/dev/null 2>&1 && [ -z "$version" ]; then
  fail "curl is required to resolve the latest release"
  exit 1
fi

os_name="$(uname -s | tr '[:upper:]' '[:lower:]')"
case "$os_name" in
  linux) os_name="linux" ;;
  darwin) os_name="darwin" ;;
  freebsd) os_name="freebsd" ;;
  *) fail "Unsupported OS: $(uname -s)"; exit 1 ;;
esac

arch_name="$(uname -m)"
case "$arch_name" in
  x86_64|amd64) arch_name="amd64" ;;
  aarch64|arm64) arch_name="arm64" ;;
  armv7l|armv7) arch_name="arm-7" ;;
  armv6l|armv6) arch_name="arm-6" ;;
  armv5l|armv5) arch_name="arm-5" ;;
  *) fail "Unsupported architecture: $(uname -m)"; exit 1 ;;
esac

if [ -z "$version" ]; then
  info "Resolving latest Gitea CLI release ..."
  latest_json="$(curl --fail --silent --show-error --location --retry 3 "${release_api}?limit=1")"
  version="$(printf '%s' "$latest_json" | sed -n 's/.*"tag_name":"v\{0,1\}\([^"]*\)".*/\1/p' | head -n 1)"
  if [ -z "$version" ]; then
    fail "Could not parse latest release version from ${release_api}"
    exit 1
  fi
fi

tag="v${version}"
asset="tea-${version}-${os_name}-${arch_name}"
asset_url="${download_base}/${tag}/${asset}"
checksums_url="${download_base}/${tag}/checksums.txt"

if [ "$dry_run" = 1 ]; then
  if [ "$json_output" = 1 ]; then
    printf '{"ok":true,"dryRun":true,"version":"%s","asset":"%s","url":"%s","destination":"%s/tea"}\n' \
      "$version" "$asset" "$asset_url" "$bin_dir"
  else
    info "Dry run only."
    printf '  version: %s\n' "$version"
    printf '  asset: %s\n' "$asset"
    printf '  url: %s\n' "$asset_url"
    printf '  destination: %s/tea\n' "$bin_dir"
  fi
  exit 0
fi

tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/gitea-cli-install.XXXXXX")"
trap 'rm -rf "$tmp_dir"' EXIT

info "Downloading ${asset} ..."
curl --fail --silent --show-error --location --retry 3 --output "${tmp_dir}/${asset}" "$asset_url"
curl --fail --silent --show-error --location --retry 3 --output "${tmp_dir}/checksums.txt" "$checksums_url"

if [ ! -s "${tmp_dir}/${asset}" ]; then
  fail "Downloaded binary is empty"
  exit 1
fi

expected_sum="$(awk -v name="$asset" '$2 == name { print $1; exit }' "${tmp_dir}/checksums.txt")"
if [ -z "$expected_sum" ]; then
  fail "No checksum entry found for ${asset}"
  exit 1
fi
actual_sum="$(sha256sum "${tmp_dir}/${asset}" | awk '{ print $1 }')"
if [ "$actual_sum" != "$expected_sum" ]; then
  fail "Checksum mismatch for ${asset}"
  exit 1
fi
ok "Checksum verified"

mkdir -p -- "$bin_dir"
tmp_target="${bin_dir}/.tea.install.$$"
cp -- "${tmp_dir}/${asset}" "$tmp_target"
chmod 0755 -- "$tmp_target"
mv -f -- "$tmp_target" "${bin_dir}/tea"
ok "Installed tea to ${bin_dir}/tea"

if ! PATH="${bin_dir}:${PATH}" command -v tea >/dev/null 2>&1; then
  fail "tea installed but not found on PATH; add ${bin_dir} to PATH"
  exit 1
fi

version_output="$(PATH="${bin_dir}:${PATH}" tea --version 2>&1 || true)"
ok "Installed: ${version_output}"

if [ "$json_output" = 1 ]; then
  escaped_version="${version_output//\"/\\\"}"
  printf '{"ok":true,"version":"%s","destination":"%s/tea","teaVersion":"%s"}\n' \
    "$version" "$bin_dir" "$escaped_version"
else
  if ! printf '%s' "$PATH" | tr ':' '\n' | grep -Fxq "$bin_dir"; then
    printf '%sNote: %s is not on PATH in this shell.\n' "$(cli_emoji '⚠️')" "$bin_dir" >&2
  fi
  printf "%sGitea CLI ready. Run 'tea login add' or 'tea login --help' to connect.\n" "$(cli_emoji '✅')" >&2
fi
