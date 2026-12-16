# Spotify snap slow startup

## Purpose

Diagnose Spotify snap slow startup, remove oversized disposable cache safely,
and make shortcut/manual launches clean it again before it grows back.

## Context and scope

- Live snap Spotify keeps Chromium and app cache under
  `~/snap/spotify/common/.cache/spotify`; login and preferences are under the
  snap config tree (`~/snap/spotify/99/.config/spotify`).
- Old `scripts/executable_spotify-clean` targeted nonexistent
  `~/.cache/spotify/mercury.db`; it was commented out in i3.
- Baseline live cache was 23G: `Data` 20G, `Browser` 1.2G, `Default` 803M,
  `Users/<user>/primary.ldb` 575M. Baseline startup over 10s read about
  512MB logical / 162MB disk and spent about 24 CPU seconds across processes.
- Scope: cache cleanup script, i3 and fish launch paths, test, docs, and
  postmortem memory. Do not touch unrelated dirty files:
  `data/usage-history.json`, `scripts/executable_volmix`,
  `dot_local/bin/executable_fm-pr-comment-webhook`,
  `dot_local/bin/executable_fm-resume-e2e`, or untracked `fm-resume-loop` work.

## Assumptions and decisions

- `Data`, Chromium caches/code caches/shader caches, crash metrics, and
  `Users/*/primary.ldb` metadata cache are disposable. `Storage` and config/prefs
  stay to avoid removing offline or login state.
- Cleanup runs only when stopped and either total cache reaches 2048MB or
  primary LevelDB metadata cache reaches 128MB. Active sessions skip cleanup and
  hand off to the normal launcher.
- i3 and fish launches both go through `spotify-clean`; `--clean` and
  `--clean-only` require Spotify stopped.

## Checklist

- [x] Record baseline cache sizes and live startup IO/CPU evidence.
- [x] Add failing cleanup regression test.
- [x] Replace stale cleanup script with size-gated safe cleanup and launch.
- [x] Wire i3 and fish launches to cleanup script.
- [x] Run live cleanup and measure post-clean startup.
- [x] Write living postmortem and update docs/smoke test guidance.
- [x] Update tracked postmortem ledger and run targeted check.
- [x] Run tests, refresh config, verify deployed files, commit and push only task files.

## Verification

- `bash tests/test_spotify_clean.sh` passed (`PASS test_spotify_clean`).
- `python3 -B tests/test_postmortem_memory.py` has a pre-existing unrelated
  whole-corpus failure on missing `/home/example` roots; targeted check below
  passed.
- `python3 dot_agents/skills/postmortem-memory/scripts/postmortem_memory.py check --postmortem /home/kevin/linux-config/docs/postmortem/2026-12-16-spotify-slow-startup.md`
  passed with no errors after ledger registration.
- `refresh-config` ran; deployed `~/scripts/spotify-clean` and fish function
  matched source; live i3 config `Mod4+s` routed to `~/scripts/spotify-clean`
  and `i3 -C -c ~/.config/i3/config` exited 0.
- Live start through deployed script opened logged in; cache settled at 194M.

## Risks and rollback

- Cleanup deletes cache only when stopped; rollback is restoring previous script
  and i3/fish lines. Cache regenerates automatically; worst case user re-logins
  if Spotify ignores snap config, but login files are preserved.

## Progress and evidence

- Baseline: 23G cache; startup at 10s: 512.5MB rchar, 161.7MB read_bytes,
  ~23.8 CPU s.
- Post-clean: 142M cache; same window: 89.0MB rchar, 15.9MB read_bytes.
- `--clean-only` removed disposable caches and preserved
  `~/snap/spotify/99/.config/spotify/prefs`.
