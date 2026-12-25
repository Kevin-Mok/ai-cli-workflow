#!/usr/bin/env bash
# build-bmoi carries the old bchez records over once, and never over newer ones.
set -euo pipefail
script="$(cd "$(dirname "$0")/.." && pwd)/scripts/executable_build-bmoi"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
mkdir -p "$t/src/scripts" "$t/state/bchez"
printf '#!/bin/sh\nexit "${FAIL:-0}"\n' > "$t/src/scripts/build"; chmod +x "$t/src/scripts/build"
run() { env BMOI_SRC="$t/src" XDG_STATE_HOME="$t/state" "$@"; }
echo old > "$t/state/bchez/state.json"
run bash "$script" --dry-run; [ ! -e "$t/state/bmoi" ]
if run FAIL=1 bash "$script"; then echo 'a failed build must fail'; exit 1; fi; [ ! -e "$t/state/bmoi" ]
run bash "$script" >/dev/null; [ "$(cat "$t/state/bmoi/state.json")" = old ]
echo new > "$t/state/bmoi/state.json"
run bash "$script"; [ "$(cat "$t/state/bmoi/state.json")" = new ]
rc=0; BMOI_SRC="$t/none" bash "$script" 2>/dev/null || rc=$?; [ $rc -eq 3 ]
echo '✅ build-bmoi record copy verified.'
