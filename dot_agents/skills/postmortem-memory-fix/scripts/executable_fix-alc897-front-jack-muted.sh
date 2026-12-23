#!/usr/bin/env bash
# Repair: ALC897 front headphone jack silent because the saved dual-jack
# output state is "speakers" and login muting the Front playback switch.
# Symptom class: local-alc897-front-jack-muted. Idempotent; no sudo.
set -euo pipefail

prefix='🔊 '
if [[ ${1:-} == --plain ]]; then
  prefix=''
  shift
fi
if (( $# )); then
  printf '%sUsage: fix-alc897-front-jack-muted [--plain]\n' "$prefix" >&2
  exit 2
fi
if ! command -v aplay >/dev/null || ! command -v amixer >/dev/null; then
  printf '%sInstall alsa-utils to repair ALC897 headphone output.\n' "$prefix" >&2
  exit 1
fi
if ! cards=$(LC_ALL=C aplay -l 2>/dev/null); then
  printf '%sCould not list sound cards; check desktop audio access.\n' "$prefix" >&2
  exit 1
fi
card=$(awk '/^card [0-9]+:.*ALC897 Analog/ {sub(/:/, "", $2); print $2; exit}' <<< "$cards")
if [[ -z $card ]]; then
  printf '%sSkipping: no ALC897 card found on this host.\n' "$prefix"
  exit 0
fi
for control in Front Surround; do
  if ! amixer -q -c "$card" sset "$control" unmute 2>/dev/null; then
    printf '%sCould not unmute %s on ALC897 card %s.\n' "$prefix" "$control" "$card" >&2
    exit 1
  fi
done
state_file=${XDG_STATE_HOME:-$HOME/.local/state}/dual-jack-output
mkdir -p "${state_file%/*}"
printf 'both\n' > "$state_file"
if [[ $(amixer -c "$card" sget Front 2>/dev/null) != *'[on]'* ]]; then
  printf '%sFront headphone path still muted on ALC897 card %s.\n' "$prefix" "$card" >&2
  exit 1
fi
printf '%sFront headphones + rear aux enabled; saved output state set to both.\n' "$prefix"
