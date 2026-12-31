# Hex lost its window and recording HUD after an X server restart

Reported as "hex is broken again" after the earlier dictation end-label fix.
Dictation, the `Menu` toggle, and the `dictating`/`dictated` notifications still
worked, but the Hex window and recording HUD were gone.

## Evidence

- `hex status` showed `Listener running: Recording (The Hex window and recording
  HUD stopped (event loop: os error ... Failed to open connection to X server).
  Dictation still works; restart Hex to try again.)` and `Window closed`.
- `hex window show --json` answered `status: error`, `code: unavailable` with the
  same X-connection message, so the UI could not be reopened in place.
- Journal timeline on 2026-12-30: the X connection broke at 15:42:17, systemd
  restarted `hex.service` at 15:42:21, the window event loop failed at 15:42:22,
  and the new Xorg only started at 15:42:26. `RestartSec=3` ran Hex before the
  replacement X server answered.
- A dictation toggle produced the `dictated` popup and `idle` status, so the
  prior end-label remedy still held; this was a different failure.

## Cause

`hex.service` has `Restart=on-failure`, so an X server restart that killed Hex
brought it back three seconds later, before the replacement Xorg was ready. Hex
then ran headless and never retried opening its window. The unit was also
disabled as a login daemon and was started by a leftover autostart entry, so
`graphical-session.target` and the session lifecycle never owned it.

## Remedy

- `scripts/executable_hex-wait-display` waits for `$DISPLAY` to answer before
  Hex starts, with a 30s cap, and starts Hex anyway after the cap so headless
  dictation survives a genuinely absent display.
- A tracked `hex.service.d/wait-for-display.conf` drop-in runs that wait as
  `ExecStartPre`.
- `hex.service` is enabled into `graphical-session.target`. `i3-graphical-session.service`
  (started with `exec_always` from the i3 config) pulls that target in as a
  dependency, because the target refuses manual starts.
- The stale `~/.config/autostart/anomaly.hex.desktop` duplicate was moved aside
  to `.disabled`; Hex itself reports login startup through its service.

## Verification

- `python3 -m unittest tests.test_hex_wait_display`: 4 tests pass (skip without
  display, immediate answer, late display, timeout starts anyway).
- Live chain: `systemctl --user stop graphical-session.target` left Hex
  inactive; `systemctl --user start i3-graphical-session.service` brought the
  target and Hex active, with `hex-wait-display: :1 already answers` and
  `Started hex.service - Hex background dictation` in the journal.
- After the chain restart `hex window show --json` answered `done`, and
  `hex status --json` reported `window: {open: true}`; dictation status was
  `idle`.
- `systemctl --user is-enabled hex.service`: `enabled`.

Limits: the wait is activated only on the next `hex.service` start; a live
recovery still needs one restart (done here). A display that never returns
leaves Hex headless by design. `media-screensaver.service` and
`terminal-watchdog.service` share `PartOf=graphical-session.target`; the test
stop restarted them manually afterward because they are not enabled into that
target.

Lookup: `postmortem_memory.py search "hex window HUD stopped X server"` returned
nearest hits for xrandr starvation, font restart and launch watchers, none
applicable; `fix-search "hex"` had no registered fix. The prior
`2026-12-30-hex-dictation-end-label.md` report covers only the notification
label and did not reproduce here.
