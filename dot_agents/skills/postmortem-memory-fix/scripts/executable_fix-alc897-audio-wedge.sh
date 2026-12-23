#!/usr/bin/env bash
# Repair: ALC897 jacks silent after boot although PipeWire fed the DAC.
# Symptom class: local-alc897-boot-audio-wedge. Stops the user audio stack,
# pokes the codec with a raw tone on the hardware PCM, then restarts the stack.
# Audible blip for ~1 s; all playback pauses. Idempotent; no sudo.
# --check reports state without touching audio.
set -euo pipefail

prefix='🔊 '
check_only=0
if [[ ${1:-} == --plain ]]; then
  prefix=''
  shift
fi
if [[ ${1:-} == --check ]]; then
  check_only=1
  shift
fi
if (( $# )); then
  printf '%sUsage: fix-alc897-audio-wedge [--plain] [--check]\n' "$prefix" >&2
  exit 2
fi
for tool in aplay amixer pactl systemctl journalctl; do
  if ! command -v "$tool" >/dev/null; then
    printf '%sMissing %s; install alsa-utils, pulseaudio-utils and systemd.\n' "$prefix" "$tool" >&2
    exit 1
  fi
done
signature=no
if journalctl --since boot --no-pager 2>/dev/null \
  | grep -q "': playback open failed: Device or resource busy"; then
  signature=yes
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
if (( check_only )); then
  printf '%sBoot device-busy signature: %s; ALC897 card %s present.\n' "$prefix" "$signature" "$card"
  exit 0
fi
tone=$(mktemp --suffix=.wav)
trap 'rm -f "$tone"' EXIT
if ! ffmpeg -hide_banner -loglevel error -f lavfi -i "sine=frequency=800:duration=1" \
  -ar 48000 -ac 4 "$tone" -y 2>/dev/null; then
  printf '%sffmpeg is required to reinitialize the ALC897 codec.\n' "$prefix" >&2
  exit 1
fi
systemctl --user stop pipewire-pulse pipewire wireplumber 2>/dev/null || true
if ! aplay -q -D "plughw:$card,0" "$tone" >/dev/null 2>&1; then
  printf '%sCould not open plughw:%s,0; check `fuser -v /dev/snd/*`.\n' "$prefix" "$card" >&2
  systemctl --user start pipewire wireplumber pipewire-pulse 2>/dev/null || true
  exit 1
fi
systemctl --user start pipewire wireplumber pipewire-pulse 2>/dev/null || true
for _ in 1 2 3 4 5; do
  pactl list short sinks 2>/dev/null | grep -q 'alsa_output.pci-0000_30_00.6.pro-output-0' && break
  sleep 1
done
if ! pactl list short sinks 2>/dev/null | grep -q 'alsa_output.pci-0000_30_00.6.pro-output-0'; then
  printf '%sALC897 hardware sink is still missing after restart.\n' "$prefix" >&2
  exit 1
fi
for control in Front Surround; do
  amixer -q -c "$card" sset "$control" unmute 2>/dev/null || true
done
printf '%sAudio stack restarted and ALC897 codec reinitialized.\n' "$prefix"
