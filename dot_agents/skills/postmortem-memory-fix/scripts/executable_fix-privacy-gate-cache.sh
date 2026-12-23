#!/bin/bash
# Permanent fix: warm and reinstall the privacy-gate index cache.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: fix-privacy-gate-cache [--repo PATH] [--dry-run] [--plain]

Reinstalls the installed privacy-gate hook bundle from the checked-out gate and
warms its content-addressed index cache, then reports cold and warm scan times.
Non-destructive: it only refreshes the local hook bundle and .git cache file.

  --repo PATH   Repository to repair; default: git top-level of the cwd.
  --dry-run     Print the resolved commands without running them.
  --plain       ASCII output only.
  -h, --help    Show this help.
EOF
}

plain=0
dry=0
repo=""
while [ $# -gt 0 ]; do
    case "$1" in
        --repo) repo=${2:?--repo needs a path}; shift 2 ;;
        --dry-run) dry=1; shift ;;
        --plain) plain=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
    esac
done

ok() { if [ "$plain" = 1 ]; then echo "OK: $*"; else echo "✅ $*"; fi; }
info() { if [ "$plain" = 1 ]; then echo "$*"; else echo "🔄 $*"; fi; }
die() { echo "ERROR: $*" >&2; exit 1; }

for command in git python3; do
    command -v "$command" >/dev/null || die "$command is required"
done

if [ -z "$repo" ]; then
    repo=$(git rev-parse --show-toplevel 2>/dev/null) || die "run inside a git repository or pass --repo"
fi
[ -d "$repo" ] || die "repository not found: $repo"

gate="$repo/scripts/executable_privacy-gate"
[ -f "$gate" ] || die "gate script not found: $gate"

cache=$(cd "$repo" && git rev-parse --path-format=absolute --git-path privacy-gate-cache.json)
info "repository: $repo"
info "cache:      $cache"
info "gate:       $gate"

if [ "$dry" = 1 ]; then
    info "would run: python3 $gate install"
    info "would run: python3 $gate check --plain --repo $repo"
    exit 0
fi

start=$(date +%s%N)
python3 "$gate" install >/dev/null
info "hook bundle refreshed"

python3 "$gate" check --plain --repo "$repo" >/dev/null 2>&1 || die "gate reported findings; repair the candidate instead of warming the cache"
cold_ms=$(( ($(date +%s%N) - start) / 1000000 ))

warm_start=$(date +%s%N)
python3 "$gate" check --plain --repo "$repo" >/dev/null 2>&1 || die "gate failed on the warm scan"
warm_ms=$(( ($(date +%s%N) - warm_start) / 1000000 ))

[ -f "$cache" ] || die "cache file missing after a successful scan: $cache"
mode=$(stat -c '%a' "$cache")
[ "$mode" = 600 ] || die "cache permissions are $mode, expected 600"

ok "cold ${cold_ms}ms, warm ${warm_ms}ms, cache mode $mode"
