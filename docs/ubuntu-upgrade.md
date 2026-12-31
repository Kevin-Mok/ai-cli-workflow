# Back Up And Upgrade This PC To Ubuntu 26.04

Use this runbook to take a full-system backup of the running PC, confirm it can
still feed a recovery, upgrade Ubuntu 24.04 to 26.04.1 LTS, then restore the
third-party apt sources the upgrader disables. `ubuntu-upgrade` wraps the
readiness checks, the `backup-pc` run, a pre-upgrade inventory, apt-source
save/restore and the post-upgrade check; it never runs `apt`, upgrades packages,
flashes firmware or touches disks.

The main steps, in order:

1. Unmount the stale FUSE phone mount and stop drive-writing services.
2. Run `preflight --stage backup`, preview with `--dry-run`, then back up.
3. Save the package inventory and apt sources on the backup drive.
4. Upgrade within 24.04 (`apt full-upgrade`), reboot and check the kernel.
5. Run `preflight --stage upgrade`, then `do-release-upgrade`, then reboot.
6. Preview and restore the saved apt sources, then `apt update`.
7. Run `postflight`, and `login-rescue` if GDM or i3 fails.

Keep the completed bundle until the upgraded machine has booted repeatedly and
you no longer need a fallback. The bundle is unencrypted and holds credentials,
so keep the drive safe.

## Prerequisites

The backup drive must be connected and mounted read-write on a Linux filesystem
(ext4 recommended) with room for the whole PC. `/mnt/usb-8tb` is this machine's
8 TB drive; confirm the real ext4 mount before starting:

findmnt -T /mnt/usb-8tb -o TARGET,SOURCE,FSTYPE,OPTIONS

df -h /mnt/usb-8tb

Work from a real terminal where you can type your sudo password. Every sudo
command, `do-release-upgrade` and reboot in this guide is yours to run; no agent
runs them. The helper is installed from this repo with
`refresh-config scripts/executable_ubuntu-upgrade`; run
`~/scripts/ubuntu-upgrade --help` for all subcommands, flags, environment
overrides and exit codes.

Close write-heavy applications and finish database work first. Live backup
copies different files at different times, so it is not a consistent snapshot.
Stop the YouTube sync service, which writes to the same drive, and unmount the
stale phone mount that makes `df` fail and blocks preflight:

systemctl --user stop yt-xqc-sync.service

fusermount3 -u /mnt/pixel-9

## Check Readiness Before The Backup

`preflight` only reads the machine. The backup stage checks the source release
(24.04), stale FUSE mounts, the destination filesystem and free space, a
different physical disk for `/` and `/home`, and that `~/scripts/backup-pc` is
executable.

~/scripts/ubuntu-upgrade preflight --stage backup --plain

Add `--json` for one machine-readable object on stdout, `--details` for raw
command output, or `--quiet` to hide the human lines. Exit 0 means ready, 3 lists
problems that must be cleared first, 2 is a usage error.

Preview the whole backup without writing anything:

sudo ~/scripts/ubuntu-upgrade backup --dry-run

## Back Up The Running System

Run this inside tmux because it can take hours. `ubuntu-upgrade` runs the
readiness checks, then `~/scripts/backup-pc backup --live --source-root /` and
streams its progress:

sudo ~/scripts/ubuntu-upgrade backup

Wait for `BACKUP COMPLETE` and the printed bundle path under
`/mnt/usb-8tb/ubuntu-26-upgrade-backup/`, such as
`/mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26`. `--resource-percent N` passes
a CPU/memory budget through to `backup-pc` (default 75). A nonzero child status
is returned unchanged; a missing completion line after a successful run exits 3.

Then inspect the bundle, substituting the path it printed:

cat /mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26/COMPLETE

python3 -m json.tool /mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26/manifest.json

python3 -m json.tool /mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26/warnings.json

Expect `COMPLETE`, `coverage: full-system`, `consistency: live-nonatomic`, the
expected kernel and release, and no unexplained warnings. `SHA256SUMS` is
verified by the backup itself. Completion proves its own checks passed, not that
the copy was application-consistent or boot-tested.

## Capture The Pre-Upgrade State

Save the package and system inventory, and the apt sources that the upgrader
will disable. Both write only under the backup drive:

~/scripts/ubuntu-upgrade inventory --output /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/inventory

~/scripts/ubuntu-upgrade sources save --output /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/sources

The inventory writes `packages.tsv`, `manual.txt`, `snap.txt`, `flatpak.txt`,
`pipx.txt`, `os-release.txt`, `uname.txt` and `date.txt`. `sources save` copies
regular files from `/etc/apt/sources.list`, `sources.list.d` and
`preferences.d` (skipping `ubuntu.sources*`, `*.curtin.orig` and `*.save`) and
writes an `apt.sha256` ledger beside them; `sources restore` refuses a snapshot
whose bytes no longer match that ledger.

## Upgrade Within 24.04

Finish the 24.04 updates before the release upgrade:

sudo apt update

sudo apt full-upgrade

Run `sudo apt autoremove` only after reading its list and confirming it removes
no driver or kernel you still need. Then reboot, and confirm the newer 6.8
kernel (6.8.0-163 or later) and a working GDM and i3 login:

uname -r

## Upgrade To Ubuntu 26.04

The upgrade stage additionally requires a completed bundle, no pending
"upgradable from" lines, no `/var/run/reboot-required`, and an upgrader that
reports 26.04:

~/scripts/ubuntu-upgrade preflight --stage upgrade --plain

Run the release upgrade inside tmux. Accept the defaults, and answer yes when it
offers to disable third-party sources; the saved snapshot restores them later:

sudo do-release-upgrade

When it finishes, reboot:

sudo reboot

## Restore The Third-Party Apt Sources

Dry-run first and read the diff. It needs no sudo when only reading:

~/scripts/ubuntu-upgrade sources restore --snapshot /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/sources --dry-run

Expect one `would write` line per restored file, `would skip` lines with their
pattern, and a unified diff for changed files. Nothing is written. Then apply it
with sudo:

sudo ~/scripts/ubuntu-upgrade sources restore --snapshot /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/sources

`sources restore` rewrites the release suites for you: `noble` to `resolute`,
plus `-updates`, `-security` and `-backports`, in `.list` lines outside comments
and in `.sources` `Suites:` values. A snapshot name containing `noble` is written
under the matching existing `resolute` name when one exists. Other files are
copied byte for byte, unchanged files are left alone, modes are preserved, and
nothing is ever deleted.

Refresh package lists again:

sudo apt update

If a restored source has no `resolute` release, `apt update` reports a missing
`Release` file. Disable that one source (`sudo apt-add-repository -r`, or set its
`.sources` `Enabled: no`) and note it; do not leave a failing repository in
place.

## Check The Upgraded Machine

~/scripts/ubuntu-upgrade postflight --plain

`postflight` checks the release, `nvidia-smi`, `gdm3`, a running i3 session, the
installed `login-rescue`, `snap list`, and any apt source still marked
`disabled on upgrade` or `Enabled: no`. Use `--expect 26.04` to name the wanted
release and `--json` for machine output. Exit 0 means every check passed; 3 lists
what failed without a traceback.

If GDM or i3 fails to start a desktop session, run the login rescue with Kevin:

sudo /usr/local/sbin/login-rescue

If the NVIDIA driver fails, inspect `apt-cache policy nvidia-driver-580` and
reinstall `nvidia-driver-580` from the Ubuntu archive. Driver 580 is the last
branch that supports Pascal (GTX 1070), and its `resolute` packages are in the
Ubuntu archive, so no CUDA repository is needed.

## Third-Party Sources And NVIDIA

`sources restore` skips `*nvidia*` and `*cuda*` by default; `--skip GLOB` adds
another pattern. The NVIDIA CUDA `ubuntu2204` repository must stay disabled:
it publishes no `resolute` suite, and enabling it on 26.04 breaks `apt update`
and can pull an older driver. The saved `nvidia-driver-580` packages come from
the Ubuntu archive after the upgrade.

## If Something Breaks

There is no in-place downgrade. The old bundle becomes bootable again only by
restoring it onto a **replacement** disk: boot an amd64 live USB in UEFI mode,
connect the backup drive and the replacement disk, and run the helper from
inside the bundle as described in the
[dated-bundle quickstart](backup-pc-quickstart.md):

sudo /mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26/backup-pc restore --archive /mnt/usb-8tb/ubuntu-26-upgrade-backup/12-31-26/system.tar.xz --target-disk /dev/disk/by-id/REPLACEMENT-DISK-ID --dry-run

Drop `--dry-run` for the real erase, confirm with the exact `ERASE` phrase, and
boot the replacement to check login and data. `backup-pc restore` refuses the
bundle's recorded source NVMe; it is a replacement-disk workflow only.

Manual recovery copies individual files instead of booting the old system:
extract `system.tar.xz` and copy the browsable `home/` directory onto a fresh
Ubuntu install. Treat the bundle's `home/` as read-only while copying.

If the upgrade fails mid-way, or the machine boots worse than before, keep the
failing disk untouched for investigation and restore the bundle onto spare
storage. Roll back this repo's work with `git revert <sha>` in a new commit;
never rewrite the protected dirty files.

## What Is Not Verified

- A live backup is `live-nonatomic`; it is not a filesystem snapshot, so
  application data copied while running can be inconsistent.
- Full restore boot on a replacement disk has not been completed after the
  `/dev/tty` confirmation fix; only the dry run is proven.
- Secure Boot compatibility is untested.
- GDM offering the i3 session on 26.04, and the NVIDIA 580 driver on that
  release, are unproven until the upgraded machine boots and postflight passes.
