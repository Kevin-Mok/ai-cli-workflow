#!/usr/bin/env bash
# Hermetic checks for the ALC897 audio-wedge repair script.
set -euo pipefail

script="$(cd "$(dirname "$0")/.." && pwd)/dot_agents/skills/postmortem-memory-fix/scripts/executable_fix-alc897-audio-wedge.sh"
fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT
mkdir -p "$fixture/bin"

cat > "$fixture/bin/aplay" <<'STUB'
#!/bin/sh
printf "%s\n" "card 3: Generic [HD-Audio], device 0: ALC897 Analog [ALC897 Analog]"
STUB
for tool in amixer pactl systemctl ffmpeg; do
  cat > "$fixture/bin/$tool" <<'STUB'
#!/bin/sh
exit 0
STUB
done
cat > "$fixture/bin/journalctl" <<'STUB'
#!/bin/sh
exit 0
STUB
chmod +x "$fixture/bin"/*

run() {
  env PATH="$fixture/bin:$PATH" /bin/bash "$script" "$@"
}

out="$(run --check)"
test "$out" = '🔊 Boot device-busy signature: no; ALC897 card 3 present.' \
  || { printf 'unexpected check output: %s\n' "$out" >&2; exit 1; }

plain="$(run --plain --check)"
test "$plain" = 'Boot device-busy signature: no; ALC897 card 3 present.' \
  || { printf 'unexpected plain output: %s\n' "$plain" >&2; exit 1; }

if run --banana >/dev/null 2>&1; then
  printf 'unknown argument should fail\n' >&2
  exit 1
fi
printf 'alc897 audio wedge checks passed\n'
