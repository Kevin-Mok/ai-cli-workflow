#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
function_path="${repo_root}/dot_config/fish/functions/fn-progress.fish"
tmpdir="$(mktemp -d)"

cleanup() {
  rm -rf "$tmpdir"
}
trap cleanup EXIT

mkdir -p "${tmpdir}/bin"
cat > "${tmpdir}/bin/date" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -eq 0 ]; then
  printf 'Sun Dec 6 00:00:00 EST 2026\n'
elif [ "$1" = "-d" ]; then
  case "$2" in
    "2027-03-03") printf 'March 3, 2027\n' ;;
    "2026-12-05 00:00:00") printf '0\n' ;;
    "2027-03-03 +1 day") printf '7689600\n' ;;
    *) printf 'unexpected parsed date: %s\n' "$2" >&2; exit 2 ;;
  esac
elif [ "$1" = "+%s" ]; then
  printf '%s\n' "${TEST_FN_NOW:-86400}"
else
  printf 'unexpected date arguments: %s\n' "$*" >&2
  exit 2
fi
EOF
chmod +x "${tmpdir}/bin/date"
cat > "${tmpdir}/bin/fn-budget" <<EOF
#!/usr/bin/env bash
exec '${repo_root}/dot_local/bin/executable_dust-budget' "\$@" --as-of 2026-12-06
EOF
chmod +x "${tmpdir}/bin/fn-budget"

output="$(PATH="${tmpdir}/bin:${PATH}" fish --no-config -c "set -p fish_function_path '${repo_root}/dot_config/fish/functions'; source '${function_path}'; fn-progress")"
level_output="$(PATH="${tmpdir}/bin:${PATH}" fish --no-config -c "set -p fish_function_path '${repo_root}/dot_config/fish/functions'; source '${function_path}'; fn-progress 35")"
goal_output="$(PATH="${tmpdir}/bin:${PATH}" fish --no-config -c "set -p fish_function_path '${repo_root}/dot_config/fish/functions'; source '${function_path}'; fn-progress 120")"
last_day_output="$(TEST_FN_NOW=7689599 PATH="${tmpdir}/bin:${PATH}" fish --no-config -c "set -p fish_function_path '${repo_root}/dot_config/fish/functions'; source '${function_path}'; fn-progress 0")"
combined_output="$(PATH="${tmpdir}/bin:${PATH}" fish --no-config -c "set -p fish_function_path '${repo_root}/dot_config/fish/functions'; source '${function_path}'; fn-progress 20 -k 7 --plain")"

expected_combined="$(cat <<'EOF'
Fortnite Infinite Season 1
   88 days left. Ends March 3, 2027 (Toronto). 1% complete.

Level 20 of 120
   13 days ahead of pace.
   Averaging 20 levels/day. About 5 days to goal.

Infinite Kills: 7 of 40
   33 to go. Aim for 1 kill every 2.7 days (0.38/day).
   15 days ahead of pace (season target: 0.45/day).
   Averaging 7.00 kills/day. About 5 days to goal.
EOF
)"
if [[ "$combined_output" != "$expected_combined" ]]; then
  printf 'expected the compact season, level and kills sections\n%s\n' "$combined_output" >&2
  exit 1
fi

if [[ "$output" != *'📅 Fortnite Infinite Season 1'* || "$output" != *'88 days left. Ends March 3, 2027 (Toronto). 1% complete.'* ]]; then
  printf 'expected the active-season heading and deadline\n%s\n' "$output" >&2
  exit 1
fi

if [[ "$level_output" != *'🎮 Level 35 of 120'* || "$level_output" != *'24 days ahead of pace.'* || "$level_output" != *'Averaging 35 levels/day. About 2 days to goal.'* ]]; then
  printf 'expected level 35 progress, average rate and projection\n%s\n' "$level_output" >&2
  exit 1
fi

if [[ "$goal_output" != *'🎮 Level 120 of 120'* || "$goal_output" != *'Goal reached.'* ]]; then
  printf 'expected the level goal to be shown as reached\n%s\n' "$goal_output" >&2
  exit 1
fi

if [[ "$last_day_output" != *'Less than a day left.'* || "$last_day_output" != *'Averaging 0 levels/day.'* || "$last_day_output" == *'to goal'* ]]; then
  printf 'expected a readable last-day countdown and no projection with zero levels\n%s\n' "$last_day_output" >&2
  exit 1
fi
