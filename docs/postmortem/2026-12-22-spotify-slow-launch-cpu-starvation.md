# Postmortem: Spotify desktop took a minute to load

Spotify's own startup was fine; the desktop was starved of CPU and X server time by a
polling loop that re-probed the NVIDIA display layout twice a second.

Status: resolved.

## Symptom and impact

- `spotify` (snap `1.2.95.453.g0eeebbed`, window `Spotify Premium`) took about a
  minute before the library appeared.
- Impact: every app on the desktop felt sluggish; Spotify was only the loudest
  symptom. Nothing was lost.

## Evidence

- Machine baseline: 12 cores, load average 17–21, ~780 tasks, ~1365% summed CPU.
- Spotify startup itself was healthy: killing and relaunching produced a
  `IsViewable` window in 1.7–2.3s and library content within ~12.7s.
- Network was healthy: `apresolve.spotify.com` resolves in 18ms, `api.spotify.com` total
  107ms, and Spotify held long-lived established connections to its edge hosts.
- Snap disk use was small: `~/snap/spotify/common/.cache/spotify` was 200M, so the
  December cache-cleanup finding did not apply this time.
- `xrandr --listmonitors` costs ~221ms per call (`10` calls took 2.21s), and each call
  makes the NVIDIA driver log a full output probe to the journal.
- `journalctl --user` showed ~2000–2500 NVIDIA probe lines per minute while
  `media-screensaver.service` ran, and 0 within 30s of stopping it.
- `main.py` called `monitors()` (`xrandr --listmonitors`) at the top of every idle
  loop iteration, gated only by `stop.wait(.5)`, i.e. ~2 probes/second.
- Stopping the two display services dropped the NVIDIA log rate to 0 and Xorg back
  to ~0% CPU.
- Accumulated leftovers added to the load: an orphaned `bun test` from a deleted
  worktree (78% CPU for 74 min) and six stale headless Chrome clusters from
  finished playwright/chrome-devtools MCP sessions (~1.4 cores combined).

## Cause

Two independent load sources:

1. `scripts/media_screensaver/main.py` re-read X11 monitor geometry every 0.5s. On
   this NVIDIA desktop each probe is a full output detection (~220ms of serialized X
   server time), so the idle daemon monopolized the display server and flooded the
   journal.
2. Leftover CPU hogs from finished sessions (orphaned test process, abandoned MCP
   browser clusters) consumed more than a core.

Spotify's window creation and network access were never the bottleneck; the app waited
behind an oversubscribed CPU and X server.

## Remedy

- `MonitorCache` in `scripts/media_screensaver/main.py`: the idle loop reuses one
  `xrandr --listmonitors` reading for `MONITOR_REFRESH_SECONDS = 30`, refreshing only
  when the cache expires or the read fails.
- `scripts/executable_kitty-monitor-font`: `watch` reconciles on i3 desktop events and
  otherwise once per 60s idle interval instead of in a 2s loop.
- Reaped the orphaned `bun test` process and six stale MCP headless Chrome clusters
  (their Claude sessions and terminals were left alone).
- Spotify's launch path needed no change.

## Verification

- `tests/test_media_screensaver_monitor_cache.py`: 40 idle ticks at 0.5s cause exactly
  one geometry read; a failed read is not cached and retries next tick. Failed before
  `MonitorCache` existed, passes after.
- `tests/test_kitty_monitor_font.py`: 12 tests pass, including the new cadence test that
  fails when the watch interval drops back to 2s.
- Live services restarted; NVIDIA probe log fell from ~2240/min to 112/min (startup
  edge only), Xorg sampled at 0% CPU, load average fell from 17–21 to ~9.5–12.4.
- Relaunch under the lower load: main window `IsViewable` in 1086–1678ms across runs.
- After `./scripts/executable_media-screensaver install` and a `daemon-reload`, the
  installed `~/scripts/media_screensaver/main.py` matches the repo and both units are
  `active`; a fresh 60s journal window held 112 NVIDIA lines (two probes, the 30s cache).

## Lookup record

- Queries: `app slow to start high load average`, `CPU starvation desktop sluggish`,
  `media-screensaver xrandr monitor geometry`, `stale playwright chrome cluster CPU`.
- Matches: `local-snap-cache-cleanup-path` (Spotify snap caches), `local-screensaver-fullscreen-motion`
  (idle policy), `local-playwright-explicit-sandboxed-channel`. None covered slow X11 startup
  under a fast `xrandr` poller.
- Applicability: rejected as non-applicable; the snap cache was only 200M and network and
  window creation were already fast, so the recorded remedies did not apply. Diagnostic
  evidence used instead: probe-line rate per 60s journal window, per-call `xrandr` timing,
  and before/after launch timing.
- The ledger search was recorded here when reviewed after remediation; no applicable finding
  existed, so a fresh reproducer was built as the skill requires.

## Permanent fix

- `fix-list` / `fix-search "xrandr poll storm slow app launch"` returned no entry for this
  class. None was registered: the durable repair is tracked source plus regression tests
  (`MonitorCache`, `WatchCadenceTests`) applied by `./scripts/executable_media-screensaver install`,
  which is already the normal install path, so a separate one-shot repair script would add no coverage.

## Remaining limits

- A Chrome renderer tab still runs at ~80% CPU, and several live-session processes
  (ranger, ai-pace, privacy-gate hooks) spike intermittently; those were left running
  because they belong to active user sessions.
- `tests/test_media_screensaver_orientation.py` and `tests/test_media_screensaver_runtime.py`
  report pre-existing failures in this environment (blank X11 pixel captures and screen-saver
  state fixtures); they do not touch the changed code.
- A geometry change made within the 30s cache window is noticed only after the cache
  expires.
