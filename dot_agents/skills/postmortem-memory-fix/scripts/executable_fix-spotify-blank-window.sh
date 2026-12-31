#!/usr/bin/env bash
#
# fix-spotify-blank-window - registry wrapper for the Spotify blank-window recovery.
#
# Runs the deployed ~/scripts/spotify-fix with a timeout that fits inside
# fix-run's 300s budget. Read-only: the paint metric says whether the window
# ever rendered, and recovery only starts when it did not.
#
#   bash scripts/executable_fix-spotify-blank-window.sh
#
# Exit codes: 0 painted and ready, 3 not painted or unavailable.

set -euo pipefail

fix_bin="${SPOTIFY_FIX_BIN:-${HOME}/scripts/spotify-fix}"

if [ ! -x "$fix_bin" ]; then
  echo "fix-spotify-blank-window: $fix_bin is missing; deploy scripts/executable_spotify-fix with refresh-config" >&2
  exit 3
fi

exec "$fix_bin" --timeout 200 "$@"
