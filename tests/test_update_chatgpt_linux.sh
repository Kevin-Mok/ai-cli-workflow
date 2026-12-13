#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
updater="$repo_root/scripts/executable_update-chatgpt-linux"
if [[ ! -x "$updater" ]]; then
  printf 'Updater is missing or not executable: %s\n' "$updater" >&2
  exit 1
fi

fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT

cat > "$fixture/sudo" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$TEST_LOG"
if [[ "$*" == 'apt-get update' ]]; then
  exit "${TEST_REFRESH_STATUS:-0}"
fi
MOCK
chmod +x "$fixture/sudo"

export PATH="$fixture:$PATH"
export TEST_LOG="$fixture/commands"
export CHATGPT_UPDATE_OS_RELEASE_FILE="$fixture/os-release"

for distro in ubuntu debian; do
  printf 'ID=%s\n' "$distro" > "$CHATGPT_UPDATE_OS_RELEASE_FILE"
  : > "$TEST_LOG"
  "$updater" --plain
  diff -u <(printf '%s\n' 'apt-get update' 'apt-get install --only-upgrade chatgpt') "$TEST_LOG"
done

: > "$TEST_LOG"
if TEST_REFRESH_STATUS=42 "$updater"; then
  printf 'A failing APT refresh must fail the updater.\n' >&2
  exit 1
fi
diff -u <(printf '%s\n' 'apt-get update') "$TEST_LOG"

printf 'ID=fedora\n' > "$CHATGPT_UPDATE_OS_RELEASE_FILE"
: > "$TEST_LOG"
"$updater"
diff -u <(printf '%s\n' 'dnf upgrade --refresh chatgpt') "$TEST_LOG"

printf 'ID=arch\n' > "$CHATGPT_UPDATE_OS_RELEASE_FILE"
: > "$TEST_LOG"
if "$updater"; then
  printf 'An unsupported distro must fail before invoking sudo.\n' >&2
  exit 1
fi
[[ ! -s "$TEST_LOG" ]]

"$updater" --plain --help | awk '/Usage:/{ found=1 } /[^ -~]/{ exit 1 } END{ if (!found) exit 1 }'
[[ ! -s "$TEST_LOG" ]]
