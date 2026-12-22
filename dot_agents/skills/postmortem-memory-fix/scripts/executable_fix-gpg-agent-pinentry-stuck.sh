#!/usr/bin/env bash
# Clear an orphaned pinentry that blocks gpg-agent, then restart the agent.
#
# Symptom: `pass show/edit` prints a gpg line and then hangs forever without a
# pinentry prompt. Cause: a `pinentry-curses`/`pinentry-tty` process whose parent
# pass/gpg died, holding gpg-agent's single pinentry slot with no usable tty.
# This script only targets tty-less curses/tty pinentry processes that have been
# alive longer than the safety age; GUI pinentry processes are never touched.
#
# Exit codes: 0 success (including "nothing to do"), 2 usage error,
#             1 kill or agent restart failure.

set -euo pipefail

usage() {
  cat <<'EOF'
Usage: fix-gpg-agent-pinentry-stuck.sh [--dry-run] [--min-age SECONDS] [--help]

  --dry-run          Print the target processes without killing anything.
  --min-age SECONDS  Ignore pinentry younger than this age (default 30).
  --help             Show this help.

Run when pass/gpg decrypts stop prompting. On success the agent restarts on
demand and the next pass command shows its normal pinentry prompt.
EOF
}

dry_run=0
min_age=30

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run) dry_run=1; shift ;;
    --min-age) min_age="${2:?--min-age needs a value}"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$min_age" in
  ''|*[!0-9]*) echo "--min-age must be a whole number" >&2; exit 2 ;;
esac

command -v pgrep >/dev/null || { echo "pgrep not found" >&2; exit 1; }

if pgrep -f 'gpg -d' >/dev/null 2>&1; then
  echo "hung decrypt candidates:"
  pgrep -af 'gpg -d' | awk -v self="$$" '$1 != self' || true
fi

stale=()
while read -r pid; do
  [ -n "${pid:-}" ] || continue
  tty_name=$(ps -o tty= -p "$pid" 2>/dev/null | tr -d '[:space:]' || true)
  age=$(ps -o etimes= -p "$pid" 2>/dev/null | tr -d '[:space:]' || true)
  cmd=$(ps -o args= -p "$pid" 2>/dev/null || true)
  [ -n "${tty_name:-}" ] && [ "$tty_name" != "?" ] && continue
  case "$age" in
    ''|*[!0-9]*) continue ;;
  esac
  [ "$age" -ge "$min_age" ] || continue
  stale+=("$pid|$age|$cmd")
done < <(pgrep -x pinentry-curses 2>/dev/null; pgrep -x pinentry-tty 2>/dev/null)

if [ "${#stale[@]}" -eq 0 ]; then
  echo "no orphaned pinentry found; nothing to do"
  exit 0
fi

echo "orphaned pinentry processes:"
for entry in "${stale[@]}"; do
  IFS='|' read -r pid age cmd <<<"$entry"
  printf '  pid=%s age=%ss %s\n' "$pid" "$age" "$cmd"
done

if [ "$dry_run" -eq 1 ]; then
  echo "dry run: would kill ${#stale[@]} pinentry process(es) and restart gpg-agent"
  exit 0
fi

for entry in "${stale[@]}"; do
  IFS='|' read -r pid _ _ <<<"$entry"
  kill "$pid" 2>/dev/null || echo "warning: could not kill $pid" >&2
done

sleep 1

if pgrep -x gpg-agent >/dev/null 2>&1; then
  gpgconf --kill gpg-agent || { echo "gpgconf --kill gpg-agent failed" >&2; exit 1; }
fi

if pgrep -a pinentry >/dev/null 2>&1; then
  echo "warning: pinentry still running; investigate manually" >&2
  pgrep -a pinentry >&2 || true
  exit 1
fi

echo "cleared; gpg-agent restarts on demand. Retry pass/passphrase prompt now."
