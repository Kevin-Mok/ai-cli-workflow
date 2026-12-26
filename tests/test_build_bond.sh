#!/usr/bin/env bash
# build-bond finds the bond checkout, passes flags through, and fails cleanly with no checkout.
set -euo pipefail
script="$(cd "$(dirname "$0")/.." && pwd)/scripts/executable_build-bond"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
mkdir -p "$t/bond/scripts"
# shellcheck disable=SC2016
printf '#!/bin/sh\nfor a; do case "$a" in --dry-run) echo dry;; *) exit 2;; esac; done\n' > "$t/bond/scripts/build"
chmod +x "$t/bond/scripts/build"

BOND_SRC="$t/bond" bash "$script" --dry-run | grep -qx dry || { echo 'dry run did not reach the checkout build'; exit 1; }
rc=0; BOND_SRC="$t/missing" bash "$script" 2>/dev/null || rc=$?; [ $rc -eq 3 ] || { echo "missing checkout must exit 3, got $rc"; exit 1; }
rc=0; bash "$script" --nope 2>/dev/null || rc=$?; [ $rc -eq 2 ] || { echo "unknown flag must exit 2, got $rc"; exit 1; }
bash "$script" --help | grep -q 'build-bond' || { echo 'help must name the command'; exit 1; }
echo '✅ build-bond verified.'
