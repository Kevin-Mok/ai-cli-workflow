# Spotify snap slow startup from bloated metadata and cache data

## Symptom

Spotify desktop launch felt slow. Previous note suggested clearing a Spotify
database, but old cleanup script targeted `~/.cache/spotify/mercury.db`, which
does not exist for the snap install.

## Impact

Desktop Spotify launch pulled hundreds of megabytes of disposable cache into
memory and kept CPU busy after the window appeared. The stale cache also held
about 23G of disk. Login and preferences were not lost.

## Evidence

- Snap Spotify `1.2.95.453.g0eeebbed` runs from `/snap/spotify/99`; the live
  process passes `--user-data-dir=~/snap/spotify/common/.cache/spotify`.
  Login and preferences live separately in `~/snap/spotify/99/.config/spotify`.
- Baseline `~/snap/spotify/common/.cache/spotify` was 23G: `Data` 20G (903
  files across 258 hash directories), `Browser` 1.2G, `Default` 803M, and
  `Users/<user>/primary.ldb` 575M (329 `.ldb` files).
- No `mercury.db` existed under the snap tree. The LevelDB `primary.ldb` keys
  carried cache metadata such as `xmeta#cache` and `playx#audio`, not login
  configuration.
- Baseline scripted launch over 10s read about 512MB logical / 162MB from disk
  and consumed about 24 CPU seconds across Spotify processes. Window visibility
  was not slow in this probe (`mpris=0.66s`, `window_visible=0.74s`); the heavy
  cache loading and post-open CPU work matched the felt startup drag.
- After cleanup, cache dropped to 142M and the 10s launch read about 89MB
  logical / 16MB disk. A later launch through the deployed `spotify-clean`
  launcher showed `mpris=0.80s`, `window_visible=0.80s`, 143.9MB logical /
  0.3MB disk reads, and 20.4 CPU seconds; login/preferences files stayed in
  `~/snap/spotify/99/.config/spotify/prefs`.

## Root cause

Snap cache accumulated 23G of disposable audio and Chromium data plus a 575M
LevelDB metadata cache, and startup opened/loaded that large cached state. The
existing cleanup script targeted a nonexistent non-snap database path, so it
could never reclaim the real snap cache. The window-visible startup delay was
not reproduced directly; the cache size, stale cleanup path, and startup
read/CPU load are confirmed.

## Resolution

- Replaced `scripts/executable_spotify-clean` with a snap-aware launcher that
  removes disposable caches (`Data`, Chromium caches/code/shader caches, crash
  metrics, and `Users/*/primary.ldb`) only when Spotify is stopped and cache
  reaches 2048MB or `primary.ldb` reaches 128MB.
- Preserved snap config, prefs, and `Storage`.
- Routed i3 `Mod4+s` binding and fish `spotify` function through
  `~/scripts/spotify-clean`; updated the live machine-preserved i3 config too.
- Added `tests/test_spotify_clean.sh` covering oversized cleanup, small-cache
  preservation, active-session handoff, and explicit clean-only refusal.

## Status and verification

Status: `verified_fix` (runtime and code). Cleanup reduced live cache from 23G
to 142M; subsequent launcher startup stayed under 1s to window with far lower
startup reads. `bash tests/test_spotify_clean.sh` passed, deployed script and
fish function matched source, and `i3 -C -c ~/.config/i3/config` exited 0.
`python3 -B tests/test_postmortem_memory.py` still has its pre-existing
whole-corpus failure on missing `/home/example` roots; targeted check for this
report is recorded in `plans/spotify-slow-startup.md`.

## Remaining limits

Scripted window-visible startup was about 0.7-1.0s both before and after, so
this verifies cache/startup-load reduction rather than the felt content-load
duration. Launch paths that bypass `spotify-clean` (for example direct
`/snap/bin/spotify`) do not auto-clean. `Storage` stays to preserve offline
state; if a future snap layout moves login data into the cache path, the
cleanup list must be reviewed again.

## Learning record

- Lookup queries: `spotify snap cache cleanup startup` and `stale script path
  snap config cache` returned no applicable prior Spotify cache finding
  (matches were unrelated benchmark/media reader cache and general stale
  source/preservation guidance).
- Report: `docs/postmortem/2026-12-16-spotify-slow-startup.md`.
- Finding: `local-snap-cache-cleanup-path` in
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`.
- Status/evidence scope: `verified_fix`, root-cause confidence `confirmed` for
  overlarge disposable cache and stale cleanup path, verification scope
  `runtime` and `code`.
- Tracked edits: this report, README Spotify note, smoke-test action,
  operational-drift reference, and `sources.json`.
- Targeted check: `postmortem_memory.py check --postmortem
  /home/kevin/linux-config/docs/postmortem/2026-12-16-spotify-slow-startup.md`
  after ledger registration; verified result is recorded in the plan.
