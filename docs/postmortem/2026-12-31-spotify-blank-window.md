# Postmortem: Spotify opened but stayed a blank dark window

Spotify's window was mapped, visible and titled, but painted nothing: a uniform
`#121212` rectangle with 18 stray white pixels. The app had never finished
starting, held its single-instance lock, and ignored SIGTERM, so every later
launch reported "Opening in existing browser session" and changed nothing.

Status: `verified_workaround` (runtime) plus a code-tested recovery command.
Root cause of the wedged first launch: `unresolved`.

## Symptom and impact

- Snap Spotify `1.2.95.453.g0eeebbed` (revision 99), window `Spotify Premium`,
  on i3 workspace 10 (🎵) on HDMI-0 (BenQ GW2760HL).
- User report: "spotify not opening", then "black screen for spotify".
- Impact: no music UI for about 86 minutes; relaunch attempts appeared to do
  nothing. Nothing was lost: login and prefs were never written by that
  process, so no state was corrupted.

## Evidence

- `xdotool search --class spotify` found the window; `xwininfo` reported
  `Map State: IsViewable`, 1910x941 at 5893,586, `_NET_WM_PID` = the main
  process.
- Pixel capture was the deciding measurement:
  `import -window <id>` plus `identify -format '%[fx:standard_deviation*255]'`
  gave `mean 18.0`, `std 1.28-1.85`; the histogram was 1,797,148 pixels of
  exactly `(18,18,18)` and 18 white pixels. A healthy capture of the same
  window later measured `std 50.5-52.0`.
- The renderer process had used 1.8 s CPU after 77 minutes
  (`utime 11 + stime 169` ticks, 19 threads) and sat in `futex_wait_queue`:
  it never composited a frame.
- No `~/snap/spotify/common/.config` existed, so the client never reached the
  prefs-writing part of startup.
- SIGTERM was ignored; only `kill -9` on the snap process tree cleared it.
- Environment at the time: load average 83-99, swap 100% used (0 free, later
  425MB), NVIDIA GTX 1070 on driver 580.126.20, 6454MiB/8192MiB VRAM in use
  (Xorg alone 3286MiB), and a `tar`/`xz -9e` 9-thread system backup running
  since 15:01. Xorg was briefly sampled in `D` state on a userspace rwlock.
- `~/snap/spotify/common/.cache/spotify` was 1382MB, below `spotify-clean`'s
  2048MB auto-clean threshold and below the 128MB `primary.ldb` threshold, so
  the launcher's automatic cleanup never fired.
- `open.spotify.com` answered 200 in 0.42s and network services were up, so
  network was not the blocker.

## Cause

Confirmed: the client wedged before its first paint. The renderer stayed idle,
prefs were never written, and the process ignored SIGTERM while its window kept
a stale dark surface. A relaunch could not help because the wedged process held
the single-instance lock.

Not isolated: why that instance wedged. The run coincided with an extreme
desktop load (load average 83-99, swap exhausted, 79% VRAM in use) driven by
the xz backup, Chrome and a `cargo build`, and Xorg briefly blocked on a lock.
CPU/IO starvation is the leading explanation, but no single trigger was proven
and the fresh relaunch painted within about 60s under the same loaded
environment.

Secondary finding: `assign [class="spotify"] $ws10` in the i3 config never
matched. Spotify's `WM_CLASS` is `("spotify", "Spotify")` and i3 class regexes
are case-sensitive, so the music-workspace assignment had been dead since it
was written; the workspace only worked because `Mod4+s` switches there first.

## Remedy

- `scripts/executable_spotify-fix` (deployed `~/scripts/spotify-fix`) measures
  the window's paint metric and, when blank, kills the snap tree with SIGKILL,
  runs `spotify-clean --clean-only`, relaunches detached and waits up to 240s
  for a painted window, then focuses it. A healthy window is only focused.
  `--check` is read-only, `--dry-run` mutates nothing, `--json` and `--plain`
  give a stable result surface, and `--no-focus` keeps i3 focus alone.
- Live recovery that proved the remedy: kill -9, `spotify-clean --clean-only`
  (cache 1382MB → 128MB), relaunch through `spotify-clean`; the window painted
  `std 52` within one minute.
- `dot_config/i3/config.tmpl` and the live `~/.config/i3/config`: the assignment
  is now `assign [class="(?i)^spotify$"] $ws10`, and `Mod4+s` runs
  `~/scripts/spotify-fix` instead of `~/scripts/spotify-clean`.
- `sync-paths`: added `scripts/executable_spotify-fix`; `refresh-config`
  deployed it.

## Verification

- `bash tests/test_spotify_fix.sh` passes: help and argument contract (unknown
  flag and bad timeout exit 2), healthy window focused without a kill, blank
  `--check` read-only, blank fix kills, cleans, relaunches and reports the new
  paint metric, `--dry-run` mutates nothing, `--json` parses with the expected
  keys, `--plain` output is ASCII, and a stopped app is launched rather than
  killed.
- The test bites: reverting the focus criteria to `[class="spotify"]` makes it
  fail at "healthy fix did not focus"; restoring it passes.
- Live: `/home/kevin/scripts/spotify-fix --check` exits 0 and reports
  `paint_std=50.498`, `window 77594628`; the deployed copy is byte-identical to
  the repo source.
- `i3 -C -c ~/.config/i3/config` exits 0, and `i3-msg reload` succeeded.

## Lookup record

- Queries: `spotify not opening`, `snap app window not appearing`, `spotify`,
  and `fix-search spotify`.
- Matches: the helper returned no findings and only pre-existing ledger
  integrity errors (missing anchors for two findings and one missing reciprocal
  link), so a direct document scan was used: `2026-12-16-spotify-slow-startup`
  (bloated snap cache, fixed by `spotify-clean`) and
  `2026-12-22-spotify-slow-launch-cpu-starvation` (xrandr poll storm, fixed
  with `MonitorCache`). Neither covers a blank, never-painted window, and the
  cache size here was below the cleanup threshold those findings rely on.
- Applicability: rejected as non-applicable. Diagnostic evidence used instead:
  pixel histogram and standard deviation of the live window, renderer CPU and
  wait channel, absence of prefs, SIGTERM behavior, cache size against the
  launcher threshold, and VRAM/swap/load state.

## Permanent fix

- `local-spotify-blank-window-recovery` is registered in the skill's
  permanent-fix registry and runs the recovery wrapper
  `scripts/fix-spotify-blank-window.sh` from inside the skill directory.
- Use it only when a Spotify window is mapped but blank; a stopped app or a
  healthy window is handled by the same script without the kill path.

## Remaining limits

- The paint metric is a heuristic: `std >= 8` separates a blank `#121212`
  window (1-2) from real UI (50+), but a legitimately near-uniform page would
  be misread, and the on-screen capture reads the pixels of whatever covers the
  window, so a hidden tab measures the covering window.
- The trigger is not fixed. Heavy desktop load, swap exhaustion and VRAM
  pressure remain: the backup job and Chrome hold most of the machine.
- Recovery takes up to 240s on a loaded machine and loses playback position.
- `~/.config/i3/config` is machine-preserved and is edited alongside
  `dot_config/i3/config.tmpl`; a future refresh must keep both in step.
- The disabled spotify snap revision 97 remains installed and unused.
