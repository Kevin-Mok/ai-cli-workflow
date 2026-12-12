#!/usr/bin/env bash
# Codex-style Claude Code status line:
#   model · dir (branch) · ctx used% used/size · tokens in/out · $cost · session
# Reads the statusLine JSON on stdin. Prefers the native context_window fields;
# falls back to the transcript's latest assistant usage when they are absent.
input=$(cat)
printf '%s' "$input" > "${TMPDIR:-/tmp}/claude-statusline-last.json" 2>/dev/null

j() { jq -r "$1 // empty" <<<"$input" 2>/dev/null; }
human() { awk -v n="${1:-0}" 'BEGIN{ if(n>=1e6) printf "%.1fM",n/1e6; else if(n>=1e3) printf "%.0fk",n/1e3; else printf "%d",n }'; }

model=$(j '.model.display_name'); model_id=$(j '.model.id')
cwd=$(j '.workspace.current_dir'); [ -n "$cwd" ] || cwd=$(j '.cwd')
sid=$(j '.session_id'); transcript=$(j '.transcript_path')
cost=$(j '.cost.total_cost_usd')

# Context window: native fields first.
size=$(j '.context_window.context_window_size')
used=$(j '.context_window.current_usage | (.input_tokens // 0) + (.cache_creation_input_tokens // 0) + (.cache_read_input_tokens // 0)')
tin=$(j '.context_window.total_input_tokens'); tout=$(j '.context_window.total_output_tokens')
if [ -z "$used" ] || [ "$used" = 0 ]; then
  if [ -f "$transcript" ]; then
    used=$(tail -n 400 "$transcript" | jq -s -r '[.[] | select(.type=="assistant" and .message.usage and (.isSidechain|not)) | .message.usage] | last // {} | (.input_tokens // 0) + (.cache_creation_input_tokens // 0) + (.cache_read_input_tokens // 0)' 2>/dev/null)
  fi
fi
if [ -z "$size" ]; then
  case "$model_id" in *1m*|*1M*) size=1000000 ;; *) size=200000 ;; esac
fi
used=${used:-0}
# Unknown window but usage already past 200k: it must be a 1M-context model.
[ -z "$(j '.context_window.context_window_size')" ] && [ "$used" -gt 200000 ] && size=1000000
pct=$(( size > 0 ? used * 100 / size : 0 ))

# Color the context gauge like a fuel meter.
if   [ "$pct" -ge 80 ]; then cc='\033[01;31m'
elif [ "$pct" -ge 50 ]; then cc='\033[01;33m'
else cc='\033[01;32m'; fi
bar=$(awk -v p="$(( pct > 100 ? 100 : pct ))" 'BEGIN{ f=int(p/10); for(i=0;i<10;i++) printf (i<f?"▰":"▱") }')

branch=""
if [ -n "$cwd" ]; then
  branch=$(git -C "$cwd" --no-optional-locks symbolic-ref --short HEAD 2>/dev/null || git -C "$cwd" --no-optional-locks rev-parse --short HEAD 2>/dev/null)
fi
dir=${cwd/#$HOME/\~}

d='\033[02m·\033[00m'
out="\033[01;35m${model:-claude}\033[00m $d \033[01;34m${dir}\033[00m"
[ -n "$branch" ] && out+=" \033[00;36m(${branch})\033[00m"
out+=" $d ctx ${cc}${bar} ${pct}%\033[00m $(human "$used")/$(human "$size")"
[ -n "$tin$tout" ] && out+=" $d tok ↑$(human "$tin") ↓$(human "$tout")"
[ -n "$cost" ] && out+=" $d \$$(printf '%.2f' "$cost")"
[ -n "$sid" ] && out+=" $d \033[02m${sid:0:8}\033[00m"
printf '%b' "$out"
