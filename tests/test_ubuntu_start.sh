#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_path="${repo_root}/scripts/executable_ubuntu-start"
picom_config_path="${repo_root}/dot_config/picom/picom.conf"
xmodmap_path="${repo_root}/dot_Xmodmap"

if [ ! -x "$script_path" ]; then
  printf 'expected %s to be executable\n' "$script_path" >&2
  exit 1
fi

line_number() {
  local needle="$1"
  local path="$2"

  if ! awk -v needle="$needle" 'index($0, needle) { print NR; found = 1; exit } END { if (!found) exit 1 }' "$path"; then
    printf 'expected %s to contain: %s\n' "$path" "$needle" >&2
    exit 1
  fi
}

assert_contains() {
  local needle="$1"
  local path="$2"

  if ! rg -F -- "$needle" "$path" >/dev/null; then
    printf 'expected %s to contain: %s\n' "$path" "$needle" >&2
    exit 1
  fi
}

assert_not_contains() {
  local needle="$1"
  local path="$2"

  if rg -F -- "$needle" "$path" >/dev/null; then
    printf 'expected %s not to contain: %s\n' "$path" "$needle" >&2
    exit 1
  fi
}

assert_not_matches() {
  local pattern="$1"
  local path="$2"

  if rg --line-regexp -- "$pattern" "$path" >/dev/null; then
    printf 'expected %s not to match line: %s\n' "$path" "$pattern" >&2
    exit 1
  fi
}

mount_line="$(line_number 'GRAPHITI_VOLUME_DEVICE="/dev/sdc1"' "$script_path")"
autorandr_line="$(line_number 'start_command autorandr autorandr 4k-3-monitor' "$script_path")"
wal_line="$(line_number '"${HOME}/scripts/apply-pywal-theme" "${HOME}/Pictures/Backgrounds/dark/c4d-gemini.jpeg" &' "$script_path")"
compose_line="$(line_number 'docker compose -f docker/docker-compose-neo4j.yml up -d neo4j' "$script_path")"

if [ "$mount_line" -ge "$wal_line" ]; then
  printf 'expected /dev/sdc1 mount setup before wal startup\n' >&2
  exit 1
fi

assert_contains 'sudo mount "${GRAPHITI_VOLUME_DEVICE}" "${GRAPHITI_VOLUME_MOUNT}"' "$script_path"
assert_not_contains 'sudo -n true' "$script_path"
assert_not_contains 'Skipping Graphiti mount: sudo password required' "$script_path"
assert_contains 'docker compose -f docker/docker-compose-neo4j.yml up -d neo4j' "$script_path"
assert_not_matches '    docker compose -f docker/docker-compose-neo4j.yml up -d' "$script_path"
assert_contains 'command -v systemctl >/dev/null 2>&1' "$script_path"
assert_contains 'systemctl --user restart compositor.service' "$script_path"
assert_not_contains 'pgrep -x picom' "$script_path"
assert_contains 'command -v imwheel >/dev/null 2>&1' "$script_path"
assert_contains 'command -v dunst >/dev/null 2>&1' "$script_path"
assert_contains 'pgrep -x dunst >/dev/null 2>&1' "$script_path"
assert_contains 'dunst &' "$script_path"
assert_contains 'start_command notification-daemon notification-daemon &' "$script_path"
assert_contains 'start_command numlockx numlockx on &' "$script_path"
assert_contains 'start_command redshift "${HOME}/scripts/redshift-control" set 3000' "$script_path"
assert_contains 'start_command autorandr autorandr 4k-3-monitor' "$script_path"
assert_contains '"${HOME}/scripts/apply-pywal-theme" "${HOME}/Pictures/Backgrounds/dark/c4d-gemini.jpeg" &' "$script_path"
assert_not_contains 'wallpaper="$(/home/example/scripts/shuffler "$HOME/Pictures/Backgrounds/dim/editing" 2>/dev/null)"' "$script_path"
assert_not_contains '/home/example/scripts/apply-pywal-theme "${wallpaper}" &' "$script_path"
assert_not_contains '/usr/lib/notification-daemon-1.0/notification-daemon &' "$script_path"
assert_not_contains 'wal -i $(' "$script_path"
assert_not_matches 'refresh-rate = .*' "$picom_config_path"
assert_contains 'pointer = 1 2 3 6 7 4 5 10 11 12 8 9 13 14 15 16 17 18 19 20' "$xmodmap_path"

if [ "$compose_line" -le "$wal_line" ]; then
  printf 'expected Graphiti Neo4j startup after wal startup\n' >&2
  exit 1
fi

if [ "$autorandr_line" -ge "$wal_line" ]; then
  printf 'expected autorandr monitor profile before wal startup\n' >&2
  exit 1
fi

picom_starts="$(awk '$0 == "picom &" { count++ } END { print count + 0 }' "$script_path")"
if [ "$picom_starts" -ne 0 ]; then
  printf 'expected picom startup to be guarded instead of bare `picom &`\n' >&2
  exit 1
fi

# An i3 login has no Fish exports; run startup with only the X11 boundary present.
fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT
mkdir -p "$fixture/bin" "$fixture/home"
mkdir -p "$fixture/home/scripts"
cat > "$fixture/home/scripts/set-dual-jack-audio" <<'STUB'
#!/bin/bash
printf '%s\n' "$*" >> "$STARTUP_AUDIO_LOG"
STUB
chmod +x "$fixture/home/scripts/set-dual-jack-audio"
cat > "$fixture/bin/xset" <<'STUB'
#!/bin/bash
printf '%s\n' "$*" > "$XSET_LOG"
STUB
chmod +x "$fixture/bin/xset"

check_repeat() {
  local expected="$1"
  shift
  rm -f "$fixture/xset.log"
  rm -f "$fixture/audio.log"
  env -u XSET_DELAY -u XSET_RATE HOME="$fixture/home" PATH="$fixture/bin" \
    XSET_LOG="$fixture/xset.log" STARTUP_AUDIO_LOG="$fixture/audio.log" "$@" /bin/bash "$script_path" 2>"$fixture/stderr"
  if [ "$(cat "$fixture/audio.log")" != "--output both --restore-hardware-gain" ]; then
    printf 'expected startup to restore both jacks with hardware gain, got "%s"\n' "$(cat "$fixture/audio.log")" >&2
    exit 1
  fi
  local actual=""
  if [ -f "$fixture/xset.log" ]; then
    actual="$(cat "$fixture/xset.log")"
  fi
  if [ "$actual" != "$expected" ]; then
    printf 'expected startup repeat command "%s", got "%s"\n' "$expected" "$actual" >&2
    exit 1
  fi
}

check_repeat 'r rate 200 90'
check_repeat 'r rate 200 90' XSET_DELAY= XSET_RATE=
check_repeat 'r rate 300 90' XSET_DELAY=300
check_repeat 'r rate 200 60' XSET_RATE=60
check_repeat 'r rate 300 60' XSET_DELAY=300 XSET_RATE=60
rm "$fixture/bin/xset"
check_repeat ''
