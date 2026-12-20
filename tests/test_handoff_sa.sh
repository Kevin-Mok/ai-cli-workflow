#!/usr/bin/env bash
# RED/GREEN checks for handoff-sa using an opencode stub (echoes argv, exits 3).
set -uo pipefail
SCRIPT="$(cd "$(dirname "$0")/.." && pwd)/dot_local/bin/executable_handoff-sa"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/bin" "$tmp/repo" "$tmp/state"
printf '#!/usr/bin/env bash\nprintf "%%s\\n" "$@"\nexit 3\n' > "$tmp/bin/opencode"; chmod +x "$tmp/bin/opencode"
git -C "$tmp/repo" init -q; mkdir "$tmp/repo/plans"
echo '# p' > "$tmp/repo/plans/tracked.md"; echo '# u' > "$tmp/repo/plans/untracked.md"
git -C "$tmp/repo" add plans/tracked.md
run() { PATH="$tmp/bin:$PATH" XDG_STATE_HOME="$tmp/state" bash "$SCRIPT" "$@" 2>&1; }
pass=0
chk() { if [ "$2" = ok ]; then pass=$((pass+1)); echo "ok   $1"; else echo "FAIL $1"; fi; }

run "$tmp/repo/plans/untracked.md" X >/dev/null; [ $? -eq 2 ] && chk 'untracked plan exits 2' ok || chk 'untracked plan exits 2' no
out=$(run "$tmp/repo/plans/tracked.md" X); rc=$?
[ $rc -eq 3 ] && chk 'worker exit code propagates' ok || chk 'worker exit code propagates' no
{ grep -qx 'opencode-go/deepseek-v4.1-flash#low' <<<"$out" && grep -q 'Do card X only' <<<"$out"; } && chk 'argv has model and card' ok || chk 'argv has model and card' no
ls "$tmp"/state/handoff-sa/tracked-X-*.log >/dev/null 2>&1 && chk 'log file written' ok || chk 'log file written' no
out=$(run "$tmp/repo/plans/tracked.md" X --review)
{ grep -q 'Review card X' <<<"$out" && grep -q 'Read-only' <<<"$out"; } && chk 'review prompt is read-only' ok || chk 'review prompt is read-only' no
echo "PASS $pass/5"; [ "$pass" -eq 5 ]
