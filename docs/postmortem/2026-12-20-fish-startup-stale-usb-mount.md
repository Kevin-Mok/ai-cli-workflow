# Fish terminal startup hangs on stale USB automount paths

New Kitty terminals stopped reaching an interactive prompt after the 8 TB USB
drive disconnected. Fish startup blocked on a stale `last_dir` and a PATH entry
through a symlink into the unavailable autofs mount. The immediate state was
repaired and guarded, and a startup watchdog now kills newly opened Kitty fish
shells that fail to become ready within 10 seconds.

## Symptom and impact

- Opening a new terminal left an empty or non-responsive fish process that could
  not accept input, even though the desktop session and existing processes were
  alive.
- The 8 TB drive `/dev/sde1` had disconnected earlier (`usb 4-2: USB disconnect`
  followed by ext4 journal abort and `EIO`); `/dev/disk/by-uuid/e2f4a51f-954a-4168-a1af-2c9645d3f00a`
  and `/dev/sde` were absent. `/mnt/usb-8tb` remained as a `systemd-1` autofs
  mountpoint, so paths under it could block on access.
- The fish universal variable `last_dir` pointed into the disconnected drive
  (`/home/kevin/Pictures/profile-pics-pfp`), and fish `PATH` included
  `$HOME/Android/Sdk` where `~/Android` was a symlink to
  `/mnt/usb-8tb/Android`. `/mnt/usb-8tb` was unreachable, so fish startup
  commands touching those paths stalled.

## Lookup record

Before changing behavior, ran the read-only postmortem helper against the
tracked memory:

- `search 'fish startup hang autofs stale mount last_dir'` — no applicable
  finding; closest hits were `local-refresh-unreadable-working-directory`
  (refresh helper behavior from an already-unreadable cwd) and
  `ext-compose-app-parity`, neither covering fish startup path access or
  terminal startup deadlines.
- `search 'terminal startup watchdog stalled shell'` — no applicable finding.
- `search 'disconnected usb mount symlink hang'` — no applicable finding;
  `local-ubs-unattended-wallpaper-mount` covers wallpaper mounting at graphical
  login, not shell startup or process termination.
- Diagnostic evidence used before remediation: `fish_variables` `last_dir`,
  `~/.config/fish/config.fish` PATH and restore lines, `ls -l ~/Android` target,
  `/proc/self/mountinfo` autofs entry, `dmesg` disconnect/EIO, and a failing
  fresh interactive fish start.

## Root cause

1. The `cd` wrapper persisted the last directory universally. When the USB
   drive vanished, `last_dir` still named a directory under the stale automount.
   The startup restore line `test "$PWD" = "$HOME"; and builtin cd $last_dir && ls > /dev/null`
   had no existence/timeout guard, so startup could block while resolving the
   dead directory and listing it.
2. `PATH` contained `$HOME/Android/Sdk`, whose parent symlink resolved under the
   unavailable autofs mount. Fish vendor startup (including PATH scanning in
   `flatpak.fish`) touched those entries and blocked on the automount before the
   prompt was ready.
3. No supervisor distinguished a newly opened terminal that had not reached a
   usable prompt from an existing shell, so a slow or hung startup could leave a
   dead terminal indefinitely.

## Resolution

- Reset the live universal `last_dir` to `/home/kevin` and parked
  `~/Android` as `~/Android.symlink-parked` while its target was unavailable.
- Hardened the restore line in live `~/.config/fish/config.fish` and tracked
  `dot_config/fish/config.fish.tmpl` to require a non-empty directory that
  succeeds `timeout 0.5 test -d "$last_dir"` before `builtin cd` and listing.
- Added a startup readiness marker at the end of the interactive fish config
  (`$XDG_RUNTIME_DIR/terminal-watchdog/ready/$fish_pid`), written only for TTY
  shells with `XDG_RUNTIME_DIR` set.
- Added `scripts/executable_fish-startup-guard` plus
  `fish-startup-guard.service`/`.timer` (30s cadence): it detects autofs
  mountpoints from `/proc/self/mountinfo`, parks home PATH symlinks whose
  targets under those mounts are unreachable, restores them once reachable, and
  resets an unreachable universal `last_dir` to home. Default mode is check only;
  the service runs `--apply --quiet`.
- Added `scripts/executable_terminal-watchdog` plus
  `terminal-watchdog.service`: it tracks direct child `fish` processes of Kitty
  processes (identified from `/proc`, ignoring shells already running at service
  start), waits for the readiness marker, and after 10 seconds sends SIGTERM
  then SIGKILL to the stalled fish process tree including children such as a
  slow `lsd` or detached descendant. Nested fish shells and non-Kitty terminals
  are ignored; Kitty itself and healthy windows are not touched.
- Added regression tests `tests/test_terminal_watchdog.py` and
  `tests/test_fish_startup_guard.py`.

## Verification

- `python3 -B -m unittest tests.test_terminal_watchdog tests.test_fish_startup_guard tests.test_fish_startup -v`
  passed 7 tests: hung fish with a TERM-ignoring child killed after the deadline,
  ready terminal preserved, pre-existing fish ignored, unavailable PATH symlink
  parked then restored when reachable, dead `last_dir` reset, live symlink and
  live `last_dir` preserved, and existing fish startup guard behavior.
- `fish -n ~/.config/fish/config.fish` passed; a PTY `fish -ic` probe reached its
  command and wrote the readiness marker for its fish PID.
- A live fake-Kitty integration probe logged `not ready after 10s` and
  `SIGKILL grace elapsed` for a stalled shell while a healthy marker-writing shell
  remained alive past the deadline.
- Scoped deployment matched the live scripts and unit file (`cmp`), `terminal-watchdog.service`
  and `fish-startup-guard.timer` were enabled and active, and
  `~/scripts/fish-startup-guard --apply --quiet` exited 0 with `last_dir` live
  and `~/Android.symlink-parked` preserved while the drive remained absent.

## Remaining limits and drive recovery

- The USB drive is still physically disconnected and `/mnt/usb-8tb` remains an
  autofs mountpoint with no device. `~/Android` stays parked until the drive is
  re-enumerated and the guard runs again.
- The watchdog only covers new Kitty child fish shells during startup. Slow
  commands typed after the prompt is ready, existing hung shells, nested fish,
  and other terminal emulators are outside its scope.
- The guard only repairs symlinks under home that resolve into detected autofs
  mounts and a single unreachable `last_dir`; it does not mount disks or repair
  filesystems.
- To recover the drive, wait for a fresh kernel enumeration (do not assume a
  literal `/dev/sdX`), check the enclosure power/cable, verify the fstab UUID,
  then mount `/mnt/usb-8tb` and let `fish-startup-guard.timer` restore
  `~/Android`. The Discord archive on the drive remains at commit `6429213`;
  verify its journal/integrity before resuming fetch.
