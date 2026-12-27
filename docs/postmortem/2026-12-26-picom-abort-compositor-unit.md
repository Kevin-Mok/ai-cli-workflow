# Picom abort left the desktop without a compositor

A picom crash removed `_NET_WM_CM_S0` ownership, so every ARGB terminal window
turned opaque. The desktop compositor now runs as a restart-on-failure user
unit instead of a pgrep-guarded background job.

## Symptom and impact

Bitty's window showed its 70% background colour as an opaque fill and no
wallpaper was visible through it. Kitty had the same opacity loss. This is the
same user-visible failure as
[2026-10-29-kitty-missing-compositor.md](2026-10-29-kitty-missing-compositor.md),
but with a crash as the cause instead of an absent startup path.

## Evidence

- picom aborted on 2026-12-26 at 16:01:53 with
  `backend.c:204: paint_all_new: Assertion '!(w->flags & WIN_FLAGS_PIXMAP_NONE)' failed`.
- The abort left no compositor process and nothing owned `_NET_WM_CM_S0`;
  `XGetSelectionOwner` returned 0.
- A manually started picom (PID 3035351, started 18:53) later owned the
  selection again. A new unit-started picom exited 1 with
  `session_init FATAL ERROR: Another composite manager is already running`
  until that stray instance was stopped, so a service cannot take over while an
  unmanaged picom is alive.
- Bitty's renderer had a separate fault: boxes for glyphs the single Hack Nerd
  Font Mono face lacks. That was fixed in
  [`plans/kitty-parity.md`](https://github.com/Kevin-Mok/bitty/blob/main/plans/kitty-parity.md)
  in the Bitty repository, not here.

## Resolution

`dot_config/systemd/user/compositor.service` runs `/usr/bin/picom` with
`Restart=on-failure`, `RestartSec=1`, `StartLimitIntervalSec=60` and
`StartLimitBurst=10`. The unit is named for its role so a future Blood
compositor replaces picom through a drop-in that clears `ExecStart`:

```ini
[Service]
ExecStart=
ExecStart=/path/to/new-compositor
```

`scripts/executable_ubuntu-start` now imports the X environment and restarts the
unit instead of starting picom with `&`. `sync-paths` ships the unit, and
`tests/test_ubuntu_start.sh` asserts the unit restart and the absence of the
`pgrep -x picom` guard.

## Verification

- `bash tests/test_ubuntu_start.sh && systemd-analyze --user verify dot_config/systemd/user/compositor.service` exits 0. The RED form failed on the missing `command -v systemctl` assertion; a deliberately invalid unit makes `systemd-analyze` exit 1, so the check is not vacuous.
- After the stray instance was stopped: `systemctl --user start compositor.service` reported `active`, and `_NET_WM_CM_S0` gained an owner.
- Recovery: `systemctl --user kill -s ABRT compositor.service` ended picom with `code=dumped, status=6/ABRT` at 20:14:45; systemd restarted it a second later (new `MainPID`, `NRestarts=1`). Picom itself needs about 6 s to write its core after SIGABRT, so a 3 s wall-clock window measures the abort, not the restart.
- Bitty's gate `xvfb-run -a env BITTY_BENCH_PRIVATE_X=1 python3 tests/blend_check.py --plain` proves the window background reads `(0,0,19)` without a compositor and `(0,76,19)` with picom, including after a SIGKILL/restart of the compositor.
- Rendering: a real `bls` run from the `bssh` checkout inside Bitty on a private Xvfb painted 5681 red emoji pixels, so blood-drop icons are glyphs, not tofu boxes.

## Status and limits

The assertion itself is not fixed; the unit hides the crash behind a one-second
restart, so a brief flicker remains at each abort. The link between Bitty and
the crash is unproven. Existing Kitty windows may stay opaque until reopened;
Bitty blended when picom started after it. Visual wallpaper acceptance on the
live desktop is a user check, since an automated harness cannot see the screen.

## Lookup

Postmortem memory was searched for compositor restart, picom abort and
`_NET_WM_CM_S0`; the October incident supplied the selection-owner probe but no
recurrence remedy. This record adds the supervisor unit and the stray-process
hazard to that memory.
