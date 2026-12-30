# Gate templates

Copy these from `bond`, `banger`, `bring`, `bssh`, `bvid`. Keep the contract: a usage error exits 2, a failed gate exits 1, success prints one PASS line last.

## scripts/check

Per-file done-check. `MIN` is the test count the card promised; it stops a rewrite from deleting tests to pass.

```bash
#!/usr/bin/env bash
# Done-check for one source file: type-check, lint, then run its tests.
set -uo pipefail
usage() { echo "usage: scripts/check FILE.blood MIN_TESTS   (runs FILE_tests.blood; exit 0 only on PASS)"; }
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -eq 2 ] && [[ $2 =~ ^[0-9]+$ ]] || { usage >&2; exit 2; }
cd "$(dirname "$0")/.." || exit 2
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_TOOLCHAIN="X.Y.Z"  # substitute the verified workspace pin when generating this script
export BLOOD_CC="${BLOOD_CC:-$PWD/scripts/cc}"
file=$1 min=$2 tests="${1%.blood}_tests.blood"
fail() { echo "FAIL $file: $1"; exit 1; }
[ -f "$file" ] || fail "no such file"
[ -f "$tests" ] || fail "no test file $tests"
[ -x scripts/vendor ] && { scripts/vendor || fail "scripts/vendor"; }
blood check core native app || fail "blood check"
lint=$(blood lint "$file" 2>&1) || {
    # During the join nothing calls app functions yet; a full lint at the end must still be clean.
    other=$(grep -E '(warning|error) lint\[' <<<"$lint" | grep -v 'lint\[unwired_export\]')
    [[ $file == app/* && $lint == *'lint[unwired_export]'* && -z $other ]] || { printf '%s\n' "$lint"; fail "blood lint"; }
}
out=$(timeout 300 blood test "$tests" 2>&1); rc=$?
printf '%s\n' "$out" | tail -40
[ $rc -eq 0 ] || fail "blood test exit $rc"
passed=$(printf '%s\n' "$out" | grep -oE 'passed=[0-9]+' | tail -1 | cut -d= -f2)
[ "${passed:-0}" -ge "$min" ] || fail "${passed:-0} tests passed, need $min"
echo "PASS $file $passed tests"
```

Adjust the `blood check` package list to the packages the project actually has. Keep the `unwired_export` exception only while the app is not joined, and remove it in the final gate.

## scripts/cc

One clang wrapper per project so `$BLOOD_CC` is reproducible. The project override wins:

```bash
#!/usr/bin/env bash
# clang with the project's override; falls back to clang on PATH, then the newest llvm.
set -euo pipefail
cc=${BOND_CLANG:-}
if [ -z "$cc" ]; then
    cc=$(command -v clang || true)
fi
if [ -z "$cc" ]; then
    cc=$(ls -1 /usr/lib/llvm-*/bin/clang 2>/dev/null | sort -V | tail -1)
fi
[ -n "$cc" ] || { echo "error: no clang; install clang 16+ or set BOND_CLANG" >&2; exit 2; }
exec "$cc" "$@"
```

## scripts/vendor

Pin one Blood tag, copy only the packages the project uses, and apply local patches:

- `want=v$BLOOD_TOOLCHAIN`; refuse if `.ref/blood` is not exactly that tag.
- Copy into `pkg/` (or `vendor/`) only the deps named in the manifests.
- Write `pkg/.version` so the next run skips unchanged copies.
- Apply `patches/**/*.patch` with `git apply`, skipping patches already applied.
- Never edit `pkg/` by hand; every change is a patch file with a comment.

## scripts/build

- Resolve the pinned toolchain (`BLOOD_TOOLCHAIN`) and the clang wrapper.
- `blood build <entry> -o <bin>`; add `--dev` for a fast local build, `--profile` for size/speed profiles.
- `--check` runs the binary's smoke mode and requires the documented exit code and silent output.
- Print the output path last.

## Verification list

Before claiming done:

```sh
scripts/vendor
blood check app core native
blood lint app core native
blood test app core native
blood build <entry> -o <bin>
scripts/check <changed file> <min tests>
```

For shipping, add the project's packaging/install check (`scripts/build --check`, `tools/check-package`, `tests/release.sh`) and the manual checks in `docs/smoke-tests.md`.
