#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
config_path="${repo_root}/dot_config/i3/config.tmpl"

assert_binding() {
  local pattern="$1" message="$2"
  if ! rg -F "$pattern" "$config_path" >/dev/null; then
    printf '%s\n' "$message" >&2
    exit 1
  fi
}

assert_binding \
  'bindsym Menu exec --no-startup-id {{ .chezmoi.homeDir }}/scripts/hex-dictation toggle' \
  "expected the bare Menu key to toggle Hex dictation in ${config_path}"

assert_binding \
  'bindsym Mod4+Menu exec --no-startup-id {{ .chezmoi.homeDir }}/scripts/speechnotes-dictation' \
  "expected the Speechnotes dictation binding to use Super+Menu in ${config_path}"

assert_binding \
  'exec --no-startup-id {{ .chezmoi.homeDir }}/scripts/speechnotes-dictation --prewarm' \
  "expected i3 startup to prewarm Speechnotes in ${config_path}"

assert_binding \
  'exec --no-startup-id {{ .chezmoi.homeDir }}/scripts/ubuntu-start' \
  "expected i3 startup to run ubuntu-start in ${config_path}"
