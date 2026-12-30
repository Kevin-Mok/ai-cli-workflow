#!/bin/bash
# Permanent fix: repair rich-copy residue and leaked image-only xclip owners.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: fix-clipboard-rich-copy-residue [command] [options]

Commands:
  fix               Clean the live CLIPBOARD text and reap leaked owners (default).
  status            Report clipboard residue and leaked xclip owners.
  clean             Remove U+FFFC/U+FEFF residue from the live CLIPBOARD text.
  reap              Kill leaked image-only xclip processes.

Options:
  --dry-run         Show what would change without writing.
  --plain           ASCII-only output (the default already is).
  --input PATH      With clean: read text from PATH instead of CLIPBOARD.
  --output PATH     With clean --input: write cleaned text to PATH.
  --min-age SECS    With reap: only processes older than SECS (default 60).
  -h, --help        Show this help.

Exit codes: 0 clean/fixed, 1 defect found or repair failed, 2 usage error.
EOF
}

command="fix"
arguments=()
while [ $# -gt 0 ]; do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --plain) shift ;;
        fix|status|clean|reap) command="$1"; shift ;;
        --*) arguments+=("$1"); shift ;;
        *) arguments+=("$1"); shift ;;
    esac
done

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
module="$here/clipboard_rich_copy_residue.py"
[ -f "$module" ] || { echo "ERROR: missing $module" >&2; exit 1; }
command -v python3 >/dev/null || { echo "ERROR: python3 is required" >&2; exit 1; }

exec python3 "$module" "$command" "${arguments[@]}"
