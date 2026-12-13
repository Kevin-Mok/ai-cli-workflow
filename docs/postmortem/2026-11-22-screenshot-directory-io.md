# Screenshot directory I/O error after USB disconnect

On November 22, 2026, listing `~/Pictures/screenshots/desktop/unsorted` returned `EIO` after the 8 TB USB drive disconnected. This report records the device transition and the checks needed before restoring access.

The directory resolves through the `~/Pictures` symlink to `/mnt/usb-8tb/Pictures`. At 18:43:25 local time, the kernel logged a USB disconnect, failed writes to `sdd`, and an aborted ext4 journal on `sdd1`. Ten seconds later, it enumerated the 8 TB drive on the same USB port as `sde`. The mount table still showed the old `/dev/sdd1` at `/mnt/usb-8tb`, and subsequent ext4 directory reads on that mount returned error `-5`.

Postmortem memory queries `Input/output error USB disk filesystem NTFS` and `directory EIO readdir` found no applicable repair. The backup autofs finding concerns selecting the real filesystem when an automount shares its target. It does not address a disconnected backing device. Mount records and the kernel timeline supplied the direct evidence.

Live host checks confirmed the reattached `/dev/sde1` carries the UUID configured for `/mnt/usb-8tb`. Plain `ls -AU` on the screenshot directory exited 2 with `Input/output error`. Systemd still reported the `/dev/sdd1` mount active and logged repeated `target is busy` errors. Process working directories showed two fish shells holding it open, one at the mount root and one in the screenshot folder.

Access remains unresolved. Live `sudo -n -l` reported that a password is required. The recovery script at `/tmp/usb-8tb-recovery.EXGvh0N2/recover-read-only.sh` passed Bash syntax validation. It requires interactive sudo to stop the stale mount and automount, then mounts the reattached filesystem by UUID with `ro,noload` for initial data access. The script has not been run against the live mount. The cause of the disconnect and the condition of the disk are still unknown.

The first native diagnostic run of the durable replacement rejected the `lsblk --list --raw` combination before detecting the drive. Postmortem lookup for `lsblk mutually exclusive arguments raw list` found no applicable finding. A direct probe confirmed that `--raw` alone supplies the path and major/minor fields needed by the diagnostic. The replacement at [`scripts/executable_recover-usb-8tb`](../../scripts/executable_recover-usb-8tb) now confirms the stale and reattached devices with `--check`. The privileged `--apply` path passed simulated recovery and refusal cases. Live recovery still requires interactive sudo.
