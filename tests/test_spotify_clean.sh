#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_path="${repo_root}/scripts/executable_spotify-clean"

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

mockbin="${tmpdir}/mockbin"
log_file="${tmpdir}/launch.log"
mkdir -p "$mockbin"
: > "$log_file"

cat > "${mockbin}/pgrep" <<'MOCK'
#!/usr/bin/env bash
exit "${MOCK_PGREP_RC:-1}"
MOCK

cat > "${mockbin}/spotify" <<'MOCK'
#!/usr/bin/env bash
printf 'launch %s\n' "$*" >> "$TEST_LOG"
MOCK

chmod +x "${mockbin}/pgrep" "${mockbin}/spotify"

make_home() {
  home="$1"
  rm -rf "$home"
  cache="${home}/snap/spotify/common/.cache/spotify"
  mkdir -p \
    "${cache}/Data/ab" \
    "${cache}/Browser/Cache" \
    "${cache}/Default/Cache" \
    "${cache}/Users/alice/primary.ldb" \
    "${home}/snap/spotify/99/.config/spotify/Users/alice" \
    "${home}/snap/spotify/common/.config/spotify/Users/alice"
  printf 'login\n' > "${home}/snap/spotify/99/.config/spotify/prefs"
  printf 'prefs\n' > "${home}/snap/spotify/99/.config/spotify/Users/alice/prefs"
  printf 'prefs\n' > "${home}/snap/spotify/common/.config/spotify/Users/alice/prefs"
  printf 'prefs\n' > "${cache}/Users/alice/prefs"
  : > "${cache}/Users/alice/primary.ldb/000001.ldb"
  : > "${cache}/first_party_sets.db"
}

make_large_cache() {
  dd if=/dev/zero of="${cache}/Data/ab/blob.file" bs=1M count=2 status=none
  dd if=/dev/zero of="${cache}/Users/alice/primary.ldb/000001.ldb" bs=1M count=2 status=none
  dd if=/dev/zero of="${cache}/Browser/Cache/blob" bs=1M count=1 status=none
  dd if=/dev/zero of="${cache}/Default/Cache/blob" bs=1M count=1 status=none
}

run_clean() {
  : > "$log_file"
  TEST_LOG="$log_file" \
  MOCK_PGREP_RC="${MOCK_PGREP_RC:-1}" \
  PATH="${mockbin}:${PATH}" \
  HOME="${home}" \
  SPOTIFY_BIN="${mockbin}/spotify" \
  SPOTIFY_CACHE_ROOT="${cache}" \
  SPOTIFY_CLEAN_THRESHOLD_MB=2 \
  SPOTIFY_PRIMARY_LDB_MAX_MB=2 \
  bash "$script_path" "$@"
}

# Large cache: clean disposable cache, keep config/prefs, then launch.
make_home "${tmpdir}/large"
make_large_cache
run_clean
[ ! -e "${cache}/Data" ]
[ ! -e "${cache}/Browser/Cache" ]
[ ! -e "${cache}/Default/Cache" ]
[ ! -e "${cache}/Users/alice/primary.ldb" ]
[ -f "${cache}/Users/alice/prefs" ]
[ -f "${cache}/first_party_sets.db" ]
[ -f "${home}/snap/spotify/99/.config/spotify/prefs" ]
grep -qx 'launch ' "$log_file"

# Small cache: leave cache untouched and launch.
make_home "${tmpdir}/small"
run_clean
[ -d "${cache}/Data" ]
[ -f "${cache}/Users/alice/primary.ldb/000001.ldb" ]
grep -qx 'launch ' "$log_file"

# Running Spotify: never remove active cache; hand off to the launcher.
make_home "${tmpdir}/running"
make_large_cache
MOCK_PGREP_RC=0 run_clean
[ -f "${cache}/Data/ab/blob.file" ]
[ -f "${cache}/Users/alice/primary.ldb/000001.ldb" ]
grep -qx 'launch ' "$log_file"

# Explicit clean-only removes cache without launching.
make_home "${tmpdir}/clean-only"
make_large_cache
run_clean --clean-only
[ ! -e "${cache}/Data" ]
[ ! -e "${cache}/Users/alice/primary.ldb" ]
! grep -q '^launch ' "$log_file"

# Explicit clean refuses to touch a live profile.
make_home "${tmpdir}/refuse"
make_large_cache
if MOCK_PGREP_RC=0 run_clean --clean-only 2>/dev/null; then
  echo "expected --clean-only to fail while Spotify runs" >&2
  exit 1
fi
[ -f "${cache}/Data/ab/blob.file" ]
! grep -q '^launch ' "$log_file"

echo "PASS test_spotify_clean"
