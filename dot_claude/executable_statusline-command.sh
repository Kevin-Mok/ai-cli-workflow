#!/usr/bin/env bash
# Codex/OpenCode-style Claude Code status line (same segments and │ separators):
#   model (effort) │ dir │ branch │ in/out tokens │ ctx used │ left % of window │ 5h │ 7d
# Reads the statusLine JSON on stdin. Prefers the native context_window fields;
# falls back to the transcript's latest assistant usage when they are absent.
input=$(cat)
printf '%s' "$input" > "${TMPDIR:-/tmp}/claude-statusline-last.json" 2>/dev/null

j() { jq -r "$1 // empty" <<<"$input" 2>/dev/null; }
human() { awk -v n="${1:-0}" 'BEGIN{ if(n>=1e6) printf "%.1fM",n/1e6; else if(n>=1e3) printf "%.0fk",n/1e3; else printf "%d",n }'; }

model=$(j '.model.display_name'); model_id=$(j '.model.id'); effort=$(j '.effort.level')
cwd=$(j '.workspace.current_dir'); [ -n "$cwd" ] || cwd=$(j '.cwd')
sid=$(j '.session_id'); transcript=$(j '.transcript_path')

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

# Color the remaining-context figure red when little is left.
left_pct=$(( 100 - (pct > 100 ? 100 : pct) ))
if [ "$pct" -ge 80 ]; then cc='\033[01;31m'; else cc='\033[00m'; fi

branch=""
if [ -n "$cwd" ]; then
  branch=$(git -C "$cwd" --no-optional-locks symbolic-ref --short HEAD 2>/dev/null || git -C "$cwd" --no-optional-locks rev-parse --short HEAD 2>/dev/null)
fi
dir=${cwd/#$HOME/\~}

d='\033[02m│\033[00m'
out="\033[01;35m${model:-claude}${effort:+ ($effort)}\033[00m"
[ -n "$dir" ] && out+=" $d \033[01;34m${dir}\033[00m"
[ -n "$branch" ] && out+=" $d \033[00;36m${branch}\033[00m"
[ -n "$tin$tout" ] && out+=" $d in $(human "$tin") out $(human "$tout")"
out+=" $d ctx $(human "$used")"
out+=" $d ${cc}left ${left_pct}%\033[00m of $(human "$size")"

# Subscription usage limits (native rate_limits; absent for API-key sessions).
limit() { # label pct resets_at
  [ -n "$2" ] || return
  local p=${2%.*} c='\033[01;32m' left=$(( ${3:-0} - $(date +%s) )) eta=""
  [ "$p" -ge 50 ] && c='\033[01;33m'; [ "$p" -ge 80 ] && c='\033[01;31m'
  if [ "$left" -gt 0 ]; then
    if   [ "$left" -ge 86400 ]; then eta="$((left/86400))d$((left%86400/3600))h"
    elif [ "$left" -ge 3600 ];  then eta="$((left/3600))h$((left%3600/60))m"
    else eta="$((left/60))m"; fi
    eta=" \033[02m↻${eta}\033[00m"
  fi
  out+=" $d $1 ${c}${p}%\033[00m${eta}"
}
# rate_limits is absent until a session's first API reply (e.g. on --resume), and
# the limits are account-wide, so reuse the last snapshot seen by any session.
# shortcut: one shared cache file, not per account; windows past resets_at are dropped.
cache="${XDG_CACHE_HOME:-$HOME/.cache}/claude-statusline-limits.json"
if [ -n "$(j '.rate_limits')" ]; then
  mkdir -p "$(dirname "$cache")" 2>/dev/null
  j '.rate_limits' > "$cache" 2>/dev/null
  rl=$(j '.rate_limits')
elif [ -f "$cache" ]; then
  rl=$(jq -c --argjson now "$(date +%s)" 'with_entries(select(.value.resets_at > $now))' "$cache" 2>/dev/null)
fi
get() { jq -r "$1 // empty" <<<"${rl:-{\}}" 2>/dev/null; }
limit 5h "$(get '.five_hour.used_percentage')" "$(get '.five_hour.resets_at')"
limit 7d "$(get '.seven_day.used_percentage')" "$(get '.seven_day.resets_at')"
printf '%b' "$out"
