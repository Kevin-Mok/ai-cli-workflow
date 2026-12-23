#!/usr/bin/env bash
# Restore the capture source for a USB microphone whose PipeWire card profile
# drifted to "off". Safe to rerun: it only changes the profile when the card has
# no source published, and never restarts PipeWire or OBS.
#
# Usage: fix-usb-mic-card-profile-off.sh [CARD_NAME]
#   CARD_NAME  optional pactl card name; default picks the first USB microphone
#              card (name containing a "usb-" prefix), preferring "Snowball".
#
# Exit: 0 source is published; 1 no usable card or source still missing.
set -euo pipefail

say() { printf '%s\n' "$*"; }

for bin in pactl awk grep; do
  command -v "$bin" >/dev/null 2>&1 || {
    say "missing dependency: $bin"
    exit 1
  }
done

card="${1:-}"
if [[ -z $card ]]; then
  card=$(pactl list cards short 2>/dev/null |
    awk '$2 ~ /Snowball/ {print $2}' | head -n1)
fi
if [[ -z $card ]]; then
  card=$(pactl list cards short 2>/dev/null |
    awk '$2 ~ /^alsa_card\.usb-/ {print $2}' | head -n1)
fi
if [[ -z $card ]]; then
  say "no USB microphone card found in pactl list cards; check lsusb and arecord -l"
  exit 1
fi
say "card: $card"

active=$(pactl list cards 2>/dev/null | awk -v c="$card" '
  /^[ \t]*Name: / {name=$2}
  /^[ \t]*Active Profile: / && name==c {print $3; exit}
')
say "active profile: ${active:-unknown}"

base="${card#alsa_card.}"
source_name=$(pactl list short sources 2>/dev/null |
  awk -v b="alsa_input.$base" 'index($2, b) == 1 {print $2; exit}')

if [[ -n $source_name ]]; then
  say "source already published: $source_name"
  exit 0
fi

if [[ $active == pro-audio ]]; then
  say "card is already pro-audio but publishes no source; inspect 'wpctl status -k' for the device state"
  exit 1
fi

have_profile=false
if pactl list cards 2>/dev/null |
  awk -v c="$card" '/^[ \t]*Name: / {name=$2} name==c && /pro-audio:/ {found=1} END {exit !found}'; then
  have_profile=true
fi
if [[ $have_profile != true ]]; then
  say "card exposes no pro-audio profile; activate the profile that provides sources by hand"
  pactl list cards 2>/dev/null |
    awk -v c="$card" '/^[ \t]*Name: / {name=$2} name==c && /^[ \t]*[a-z-]+: / && /sources: 1/ {print}'
  exit 1
fi

say "activating pro-audio profile"
pactl set-card-profile "$card" pro-audio

source_name=$(pactl list short sources 2>/dev/null |
  awk -v b="alsa_input.$base" 'index($2, b) == 1 {print $2; exit}')
if [[ -z $source_name ]]; then
  say "profile set but no capture source appeared; inspect 'wpctl status -k' for the device state"
  exit 1
fi

say "source published: $source_name"
say "refresh the recording app device list (OBS: reopen Audio Input Capture properties)"
