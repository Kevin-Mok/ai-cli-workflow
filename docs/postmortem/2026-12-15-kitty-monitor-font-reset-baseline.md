# Kitty monitor font resizer misreads config reset as zoom

- Symptom: side-monitor Kitty windows stayed at 19pt instead of the scaled
  size, and two DP-2 windows ran at 31.92pt. `status --plain` reported
  `current == target` for all 13 windows, so the watcher looked healthy.
- Impact: wrong font size on 10 of 13 windows across a multi-week session; no
  settings changed during diagnosis.
- Evidence: baselines 25.561 (= 19 / 0.7437) on DVI-D-0 and 31.92
  (= 19 / 0.595) on HDMI-0 and DP-2. `kitty.conf` (`font_size 19`) was edited
  at 15:47:21 and auto-reloaded, which resets every OS window to the
  configured default.
- Root cause: `handle_result` treats any change in `os_window_font_size` as a
  user zoom and recomputes `baseline = current / previous["ratio"]`. A config
  reload resets a side window to the configured default (19) while its
  previous ratio is below 1, so the default is inflated into a fake baseline.
- Resolution: `handle_result` now treats a side-monitor window (ratio != 1)
  whose size lands on the configured default (`get_options().font_size`) as a
  config-reload reset (`baseline = current`), not a zoom. Covered by
  `Scaling.test_config_reload_reset_on_side_monitor_is_not_a_zoom`, which
  failed first with `[31.92, 31.92] != [19.0, 19.0]`. The watcher runs the
  repo source, so the fix was live without a restart.
- Live recovery: `restore` could not clear the already-poisoned baselines,
  because it re-applies the stored baseline and windows whose size is
  unchanged are never re-evaluated. With the service stopped, each socket was
  nudged (`set-font-size --all 1`, `once`, `set-font-size --all 0`, `once`)
  so the fixed adapter re-tracked baseline 19. The service was then started.
- Verification (2026-12-15): `python3 -m unittest tests/test_kitty_monitor_font.py`
  ran 11 tests OK. `kitty-monitor-font status --plain` showed 14 windows with
  baseline 19.000 and current 14.123 on DVI-D-0 (8), 11.310 on HDMI-0 (6);
  0 unavailable sockets. `systemctl --user is-active` reported `active`.
- Status: fixed, verified live, and committed.
- Learning:
  - Baselines live only in each Kitty process's `boss._monitor_font_state` and
    survive service restarts, so a bad baseline outlives the code that created
    it. After a logic fix, re-track existing windows; `restore` is not enough.
  - Any `kitty.conf` edit that auto-reloads resets every OS window to the
    configured default. That is now handled, but a deliberate zoom to exactly
    the default size on a side monitor is indistinguishable and is read as a
    reset.
