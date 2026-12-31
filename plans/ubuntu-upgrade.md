# Back up and upgrade this PC to Ubuntu 26.04

Use the fixed `backup-pc` to make a verified full-system bundle at
`/mnt/usb-8tb/ubuntu-26-upgrade-backup`, then upgrade the local Ubuntu 24.04
desktop to 26.04.1 LTS, restore third-party apt sources, and keep `backup-pc`
working on 26.04. One script, `scripts/executable_ubuntu-upgrade` (`~/scripts/ubuntu-upgrade`),
wraps preflight, backup, inventory, apt-source save/restore and postflight.

## Current context (measured 2026-12-31)

- Baseline commit `27956d18`, branch `main`. Source: Ubuntu 24.04.1 LTS, kernel
  6.8.0-155, UEFI `nvme0n1` (p1 vfat `/boot/efi`, p2 ext4 `/`, p3 ext4 `/home`,
  p4 swap), NVIDIA GTX 1070 on `nvidia-driver-580` from the CUDA `ubuntu2204` repo.
- `do-release-upgrade --check-dist-upgrade-only` exits 0: `New release '26.04.1 LTS' available.`
  `Prompt=lts`. 313 packages upgradable incl. kernel 6.8.0-163 and 29 nvidia packages.
  `/var/run/reboot-required` absent. `sudo` needs a password.
- Destination: `/dev/sdc1` ext4 label `usb-8tb`, mounted `/mnt/usb-8tb`, rw,
  4.3T free. Target dir `/mnt/usb-8tb/ubuntu-26-upgrade-backup` exists, empty.
  `backup-pc` takes a parent dir and creates `<MM-DD-YY>` inside it.
- `~/scripts/backup-pc` is byte-identical to `scripts/executable_backup-pc`.
  Its `source_preflight`, `validate_system_metadata` and `verify_bundle`
  hard-require `VERSION_ID=24.04` and manifest `version:'24.04'` (lines 264,
  513, 638, 742). After the upgrade, backups fail until card `backup-pc-26`.
- Stale FUSE mount `/mnt/pixel-9` (jmtpfs) makes `df` return `Input/output error`.
  Backup excludes `/mnt/*`, but `preflight` must report it until unmounted.
- Upgrader disables unknown-mirror sources: `.list` entries get comment
  ` disabled on upgrade to resolute` and `Enabled: no` for `.sources`
  (`DistUpgrade/DistUpgradeController.py:819-825, 1016-1022`). It rewrites
  `noble` suites to `resolute` itself. Archive `resolute`/`resolute-updates`
  ship `nvidia-driver-580`; deadsnakes, Docker, Tailscale publish `resolute`
  suites; NVIDIA has an `ubuntu2604` repo. CUDA `ubuntu2204` stays disabled.
- Pre-existing incidents: `docs/postmortem/2026-11-02-restore-confirmation-stdin.md`
  (restore ERASE prompt gets EOF because the heredoc launcher consumes stdin),
  registry entry `local-backup-restore-stdin-confirmation` unresolved.

## Protected dirty state (never stage or revert)

Modified: `docs/jarvis.md`, `docs/postmortem/2026-12-30-brightwick-rule.md`,
`dot_agents/skills/postmortem-memory-fix/references/browser-integrations.md`,
`dot_agents/skills/postmortem-memory-fix/sources.json`,
`dot_local/share/jarvis/server-layout.json`.
Untracked: `docs/handoffs/2026-12-24-bmoi*.md`, `plans/blood-upgrade.md`,
`scripts/executable_blood-upgrade`, `tests/test_blood_upgrade.py`.

## Decisions

- Order: fix restore confirmation, build `ubuntu-upgrade`, back up, document,
  run the manual upgrade, then accept 26.04 in `backup-pc`.
- Workers run one card at a time in the main checkout via `handoff-sa`. No
  worktree, no parallel writers. Each worker stages and commits only its card's
  owned files with `git add <paths>` and `git commit -m "<subject>" -- <paths>`;
  it never pushes. The orchestrator reruns the done-check, reads the diff,
  ticks the plan, commits the plan update, and runs fetch-rebase-push.
- Every sudo step, `do-release-upgrade` and reboot is run by Kevin in his own
  terminal (tmux for the upgrader); agents never run sudo or reboot.
- `ubuntu-upgrade` is Python 3, modeled on `scripts/executable_blood-upgrade`:
  shebang, header usage, argparse `prog="ubuntu-upgrade"`, exit 0 success / 2
  usage or bad input / 3 runtime or not-ready / 130 interrupt. Global flags
  accepted before and after the subcommand: `--plain` (ASCII, no emoji),
  `--quiet`, `--json` (one JSON object on stdout), `--details`, `--dry-run`.
  Emoji progress goes to stderr unless `--plain` (or `CLI_PLAIN=1`).
- Environment overrides (documented in `--help`, used by tests):
  `UBUNTU_UPGRADE_OS_RELEASE` (`/etc/os-release`), `UBUNTU_UPGRADE_APT_ROOT`
  (`/etc/apt`), `UBUNTU_UPGRADE_MOUNTINFO` (`/proc/self/mountinfo`),
  `BACKUP_PC` (`~/scripts/backup-pc`, resolved via `SUDO_USER` home when root).
  External commands (`apt`, `do-release-upgrade`, `nvidia-smi`, `systemctl`,
  `pgrep`, `dpkg-query`, `apt-mark`, `snap`, `flatpak`, `pipx`) resolve via PATH
  so tests prepend a fake bin directory.
- `ubuntu-upgrade` never runs `apt`, never upgrades packages, never touches
  firmware or host disks. `sources restore` writes files only, then the user
  runs `sudo apt update`.

## Ordered checklist

- [x] Commit this plan and `prompts/ubuntu-upgrade.md` (`docs(plan): add ubuntu-upgrade`).
- [x] Card `restore-tty`: ERASE prompt reads `/dev/tty`; pty regression tests; docs/incident updated.
- [x] Card `ubuntu-upgrade-check`: `preflight` and `postflight` plus unittest.
- [ ] Card `ubuntu-upgrade-backup`: `backup`, `inventory`, `sources` plus unittest.
- [x] Card `ubuntu-upgrade-docs`: runbook, smoke checks, README row.
- [ ] Card `run-upgrade`: operator runs backup and upgrade; evidence recorded here.
- [ ] Card `backup-pc-26`: accept 24.04 and 26.04 in `backup-pc`; tests and docs.
- [ ] Fetch-rebase-push after every orchestration commit; final report with status line.

## Card `restore-tty`

Goal: the restore ERASE confirmation reads the controlling terminal and cannot
hit EOF from the heredoc launcher; regression tests cover both paths.

Owned files: `scripts/executable_backup-pc`, `tests/test_backup_pc.py`,
`docs/backup-pc-quickstart.md`, `docs/backup-pc-recovery.md`, `README.md`,
`docs/postmortem/2026-11-02-restore-confirmation-stdin.md`,
`dot_agents/skills/postmortem-memory-fix/references/backup-restore-confirmation.md`.
Forbidden: every other file, especially `dot_agents/skills/postmortem-memory-fix/sources.json`
(pre-existing dirty) and any existing bundle under `/mnt/usb-8tb/sys-backup`.

Contract:

- In the embedded Python of `scripts/executable_backup-pc` add
  `TTY_PATH = '/dev/tty'` and:

  ```python
  def confirm(prompt):
      try:
          with open(TTY_PATH, 'r+') as tty:
              tty.write(prompt)
              tty.flush()
              return tty.readline().rstrip('\n')
      except OSError:
          return input(prompt)
  ```

- `restore()` replaces `try: answer=input(...) except (EOFError,KeyboardInterrupt): fail(...)`
  with `try: answer=confirm(emoji('❓') + f'Type ERASE {disk["name"]} to continue: ')`
  and the same `except (EOFError,KeyboardInterrupt): fail('Cancelled; no disk changes.')`.
  Keep the exact-match check and the recheck before erasing unchanged.
- Tests in `class RestoreTests` (or the existing restore class): set
  `patch.object(self.b, 'TTY_PATH', str(Path(self.tmp.name)/'no-tty'))` on every
  existing restore test so fallback `input` is deterministic. Add
  `test_confirm_reads_controlling_terminal`: `pty.openpty()`, write
  `b'ERASE /dev/fixture\n'` to the master, call `self.b.confirm('Type ERASE ')`
  with `TTY_PATH=os.ttyname(slave)`, assert the return is `'ERASE /dev/fixture'`,
  the prompt text was read from the master, and module `input` (patched to raise
  AssertionError) was not called. Add `test_confirm_falls_back_when_tty_unavailable`:
  nonexistent `TTY_PATH`, patched `self.b.input` returns `'NO'`, assert `'NO'`.
- RED first: with tests added before the implementation, `confirm` is missing
  and the new tests fail with AttributeError; existing tests pass because
  `restore` still calls `input`.
- Docs: in `docs/backup-pc-quickstart.md` replace `## Current Restore Blocker`
  with `## Restore Confirmation` stating the prompt now reads `/dev/tty` (run
  restore from a real terminal or SSH tty; pipeline stdin is ignored) and that
  full restore boot acceptance is still unverified. Update the same blocker
  paragraph at `docs/backup-pc-recovery.md` line 15 and the README restore row.
  In the postmortem add a `## Resolution` section with the fix, test names and
  command; change the reference entry header status to `resolved` with remedy
  and verification text; do not edit `sources.json`.
- Run `refresh-config scripts/executable_backup-pc` and verify
  `cmp scripts/executable_backup-pc ~/scripts/backup-pc` exits 0. If bmoi reports
  unrelated drift, paste its output in the report and continue.
- Done-check: `python3 -B -m unittest tests/test_backup_pc.py` prints `OK` and
  `bash -n scripts/executable_backup-pc` exits 0.
- Commit: `fix(backup-pc): read restore confirmation from the controlling terminal`.

## Card `ubuntu-upgrade-check`

Goal: `ubuntu-upgrade preflight` reports machine readiness for the backup or
upgrade stage; `postflight` checks the 26.04 result.

Owned files: `scripts/executable_ubuntu-upgrade` (new, mode 0755),
`tests/test_ubuntu_upgrade.py` (new). Forbidden: all other files.

Contract:

- Header docstring: purpose, usage examples for all subcommands, sudo
  requirement per subcommand, env overrides, exit codes.
- `ubuntu-upgrade preflight --stage backup|upgrade` (no sudo). Read release
  from `UBUNTU_UPGRADE_OS_RELEASE`. Checks:
  1. `VERSION_ID` is `24.04`; else problem `source release is <id>, expected 24.04`.
  2. Scan `UBUNTU_UPGRADE_MOUNTINFO` for any mount with fstype starting `fuse`
     whose mount point is under `/mnt/` or `/media/`; each is a problem
     `stale FUSE mount: <point> (<fstype>); unmount with fusermount3 -u <point>`.
  3. Stage `backup`: destination `--destination` (default
     `/mnt/usb-8tb/ubuntu-26-upgrade-backup`) exists or its nearest existing
     parent does; `findmnt -n -o SOURCE,FSTYPE,OPTIONS -T <path>` must report
     ext4/xfs/btrfs/f2fs with `rw`; its parent block disk (`lsblk -n -o PKNAME
     <source>` after stripping `[subvol]`) must differ from the disks of `/` and
     `/home`; free bytes (`statvfs`) must be at least used bytes of `/` plus
     `/home` (only when `/home` is a separate mount from `/`). `BACKUP_PC`
     (resolved as above) must be an executable file.
  4. Stage `upgrade`: at least one completed bundle exists: a `COMPLETE` file in
     a direct subdirectory of `--destination`; `apt list --upgradable` emits no
     `[upgradable from:` lines; `UBUNTU_UPGRADE_REBOOT_REQUIRED`
     (default `/var/run/reboot-required`) does not exist; running
     `do-release-upgrade --check-dist-upgrade-only` exits 0 and its combined
     output contains `26.04` (report its output in the problem detail when not).
- Print `U+2714/U+2718`-style lines to stderr in emoji mode or plain ASCII
  lines; always print one JSON object on stdout when `--json`:
  `{"command":"preflight","stage":"backup","ready":true,"release":"24.04","problems":[],"destination":"/mnt/usb-8tb/ubuntu-26-upgrade-backup"}`.
  Exit 0 when `problems` is empty, 3 otherwise. `--quiet` suppresses human
  lines, not JSON.
- `ubuntu-upgrade postflight [--expect 26.04]` (no sudo). Checks, each
  `{"ok":bool,"detail":str}` under `"checks"`: `release` (`VERSION_ID` in
  `UBUNTU_UPGRADE_OS_RELEASE` equals `--expect`), `nvidia` (`nvidia-smi` exits
  0), `gdm3` (`systemctl is-active gdm3` prints `active`), `i3` (`pgrep -u
  <user> -x i3` exits 0, user = `SUDO_USER` or `USER`), `login_rescue`
  (`/usr/local/sbin/login-rescue` is an executable file), `snap` (`snap list`
  exits 0), `sources` (list `*.list`/`*.sources` under `UBUNTU_UPGRADE_APT_ROOT`
  `/sources.list.d`, excluding `ubuntu.sources*`, whose content contains
  `disabled on upgrade` or `Enabled: no`; ok true lists them for review with
  detail). JSON: `{"command":"postflight","ready":bool,"checks":{...}}`. Exit 0
  when all `ok`, else 3. A failing check never raises a traceback.
- `--help` exits 0 and names `ubuntu-upgrade`; unknown flag exits 2 naming the
  flag; bad `--stage` exits 2 naming the value.
- Tests (`unittest`, subprocess of the script with `HOME`, `PATH`, env
  overrides and temp fixtures): help exits 0 and contains `ubuntu-upgrade`,
  `preflight`, `postflight`; unknown flag exits 2; missing stage exits 2.
  Ready backup fixture has 24.04 os-release, empty mountinfo, fake `findmnt`,
  `lsblk`, `statvfs` not needed (use a temp dir on the real filesystem? No:
  tests use a fake `findmnt` returning `SOURCE=/dev/sdz1 FSTYPE=ext4 OPTIONS=rw`
  and fake `lsblk` returning `sdz` for the destination and `nvme0n1` for `/`;
  make free space pass by using the real `/` destination parent? Simpler:
  `--destination` points at a temp dir, real statvfs applies, free space on
  the test disk may be smaller than used `/`+`/home`. To keep the test
  deterministic add env override `UBUNTU_UPGRADE_STATVFS_JSON`? Avoid hidden
  hook: use `--destination` temp dir and compute expectation from the real
  `os.statvfs` in the test, asserting the space problem appears or not
  accordingly; no, deterministic is required. Add documented env
  `UBUNTU_UPGRADE_SPACE_BYTES` (`free:used` integers) used only when set,
  documented in `--help` and tests. Fake `findmnt` output uses `/dev/sdz1`
  and `lsblk` maps `sdz1` to `sdz`. Assert JSON parse, `ready` true, plain
  output ASCII. FUSE fixture adds `fuse.jmtpfs /mnt/pixel-9` mountinfo line →
  problem names `/mnt/pixel-9`. Space fixture `UBUNTU_UPGRADE_SPACE_BYTES=10:20`
  → not ready. Upgrade stage: ready fixture has `backup/12-31-26/COMPLETE`,
  fake `apt` printing nothing, no reboot file, fake `do-release-upgrade`
  echoing `New release '26.04.1 LTS' available.`. Failing cases: apt prints one
  `[upgradable from: 1]` line; reboot file exists; fake upgrader exits 1; no
  bundle. Postflight ready fixture uses fake `nvidia-smi`, `systemctl`, `pgrep`,
  `snap` exiting 0, matching os-release, executable login-rescue path. To test
  `login_rescue` without `/usr/local/sbin`, use env override
  `UBUNTU_UPGRADE_LOGIN_RESCUE` default `/usr/local/sbin/login-rescue`. Failing
  `nvidia-smi` exit 1 → ready false, exit 3. `sources` check fixture has a
  `foo.list` with `# disabled on upgrade to resolute`.
- Run `refresh-config scripts/executable_ubuntu-upgrade` and verify
  `test -x ~/scripts/ubuntu-upgrade` and `cmp scripts/executable_ubuntu-upgrade ~/scripts/ubuntu-upgrade`.
- Done-check: `python3 -B -m unittest tests/test_ubuntu_upgrade.py` prints `OK`.
- Commit: `feat(scripts): add ubuntu-upgrade preflight and postflight`.

## Card `ubuntu-upgrade-backup`

Goal: wrap the `backup-pc` run, capture a pre-upgrade inventory, save apt
sources, and restore them after the upgrade.

Owned files: `scripts/executable_ubuntu-upgrade`, `tests/test_ubuntu_upgrade.py`.
Forbidden: all other files.

Contract (add to the same script; keep first-card behavior and tests green):

- `ubuntu-upgrade backup [--destination PATH] [--resource-percent N] [--dry-run]`.
  Refuse non-root with exit 3 and stderr `sudo required: sudo ubuntu-upgrade backup`.
  Run the stage-`backup` preflight checks first; on problems print them and exit
  3. Resolve `BACKUP_PC`; execute
  `[BACKUP_PC, 'backup', '--live', '--source-root', '/', '--destination', DEST]`
  plus `--dry-run` and `--resource-percent N` when given, streaming child
  output to stderr. Parse `BACKUP COMPLETE: <path>` from child stdout/stderr;
  when missing after exit 0, exit 3. JSON:
  `{"command":"backup","bundle":"<path>|null","dry_run":bool,"exit":int}`; exit
  child's nonzero status or 3. `--dry-run` passes `--dry-run` to `backup-pc`
  and changes nothing itself.
- `ubuntu-upgrade inventory --output DIR` (no sudo). Create `DIR` recursively;
  write: `packages.tsv` (`dpkg-query -W -f '${Package}\t${Version}\t${Status}\n'`),
  `manual.txt` (`apt-mark showmanual`), `snap.txt` (`snap list --all`),
  `flatpak.txt` (`flatpak list --app --columns=application,version`, empty when
  command absent), `pipx.txt` (`pipx list --short`, empty when absent),
  `os-release.txt` (copy of `UBUNTU_UPGRADE_OS_RELEASE`), `uname.txt`
  (`uname -a`), `date.txt` (UTC ISO-8601). JSON:
  `{"command":"inventory","output":"DIR","files":[...]}`. Missing required
  command exits 3 naming it.
- `ubuntu-upgrade sources save --output DIR` (no sudo). Copy regular files
  (not symlinks, not `ubuntu.sources*`, not `*.curtin.orig`, not `*.save`) from
  `UBUNTU_UPGRADE_APT_ROOT/sources.list` (if present), `sources.list.d/`,
  `preferences.d/` into `DIR/apt/...` preserving names; write
  `DIR/apt.sha256` with `sha256sum`-format lines (`<hash>  apt/<relpath>`).
  JSON: `{"command":"sources-save","output":"DIR","files":[...]}`.
- `ubuntu-upgrade sources restore --snapshot DIR [--skip GLOB]... [--apt-root DIR] [--dry-run]`.
  Uses `--apt-root` or `UBUNTU_UPGRADE_APT_ROOT`. Without `--dry-run` require
  root (exit 3 with `sudo required: sudo ubuntu-upgrade sources restore --snapshot DIR`).
  Default skip globs: `*nvidia*`, `*cuda*`; `--skip` adds to them. Iterate
  snapshot files under `DIR/apt/sources.list.d` and `DIR/apt/preferences.d`:
  skip any whose basename matches a skip glob (fnmatch) or starts
  `ubuntu.sources`; skip `apt/sources.list`. Restore destination name: if the
  name contains `noble` and a file named with `noble` replaced by `resolute`
  exists in the destination dir, use that name; else the snapshot name.
  Content rewrite: in `.list` files replace standalone tokens `noble` →
  `resolute`, `noble-updates` → `resolute-updates`, `noble-security` →
  `resolute-security`, `noble-backports` → `resolute-backports` outside `#`
  comments; in `.sources` files rewrite only the `Suites:` value tokens the
  same way. Other files copy byte-for-byte. A destination file that already
  equals the result is unchanged. `--dry-run` prints `would write <path>` and
  `would skip <name> (<pattern>)` lines plus a unified diff for changed files,
  writes nothing. Never delete files. JSON:
  `{"command":"sources-restore","dry_run":bool,"written":[...],"unchanged":[...],"skipped":[{"name":...,"pattern":...}],"snapshot_sha256_ok":bool}`.
  Before writing verify `apt.sha256` entries match snapshot bytes; mismatch is
  exit 3 and no writes.
- Tests (subprocess fixtures): backup fake `BACKUP_PC` writes its argv to a
  file, prints `BACKUP COMPLETE: /tmp/b/x` and exits 0; assert argv, JSON
  bundle, dry-run forwarding, `--resource-percent 40`, non-root refusal (tests
  run as user; skip that assertion when euid 0). Inventory with fake commands
  on PATH asserts files and content. Sources save with a temp apt root
  (sources.list.d with `deadsnakes-ubuntu-ppa-noble.sources` containing
  `Suites: noble`, `foo.list` with `deb http://x noble main`, `nvidia.list`,
  `ubuntu.sources`, symlink, `preferences.d/pin`) then restore into a temp
  destination apt root containing a pre-existing
  `deadsnakes-ubuntu-ppa-resolute.sources` that gets overwritten and
  rewritten `Suites: resolute`; assert `foo.list` rewritten to `resolute`,
  `nvidia.list` skipped with pattern `*nvidia*`, `ubuntu.sources` untouched,
  symlink not copied, preferences restored, checksum mismatch makes no writes,
  dry-run changes nothing and prints the diff, unchanged second run reports
  unchanged, and file mode 0644/0600 preserved from snapshot. Non-root real
  restore without `--dry-run` exits 3 (skip when euid 0).
- Header usage and `--help` include `backup`, `inventory`, `sources save`,
  `sources restore` and the new env overrides.
- Run `refresh-config scripts/executable_ubuntu-upgrade`; verify
  `cmp scripts/executable_ubuntu-upgrade ~/scripts/ubuntu-upgrade`.
- Done-check: `python3 -B -m unittest tests/test_ubuntu_upgrade.py` prints `OK`.
- Commit: `feat(scripts): add ubuntu-upgrade backup, inventory and sources`.

## Card `ubuntu-upgrade-docs`

Goal: one operator runbook for the backup and 26.04 upgrade, smoke checks and
README discovery row.

Owned files: `docs/ubuntu-upgrade.md` (new), `docs/smoke-tests.md`, `README.md`.
Forbidden: all other files.

Contract:

- `docs/ubuntu-upgrade.md` starts with a short plain-language overview and the
  main steps, then: prerequisites (mounted writable ext4 backup drive, terminal
  with sudo, close apps, stop `systemctl --user stop yt-xqc-sync.service` which
  writes to the same drive); exact commands for preflight, `sudo
  ~/scripts/ubuntu-upgrade backup` in tmux (hours; `--dry-run` first), inventory
  and `sources save` into `/mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/`,
  `sudo apt update && sudo apt full-upgrade && sudo apt autoremove`, reboot,
  `uname -r`, upgrade-stage preflight, `sudo do-release-upgrade` in tmux, reboot,
  `sources restore --snapshot ... --dry-run` then `sudo ... restore`, `sudo apt
  update`, `postflight`. Explain default source skips (`*nvidia*`, `*cuda*`),
  NVIDIA 580 staying on the Ubuntu archive, `login-rescue` if GDM/i3 login
  fails, and that CUDA `ubuntu2204` should not be re-enabled. Rollback section:
  old bundle stays bootable only by restoring onto a replacement disk from a
  live USB with the bundle's `backup-pc restore` (replacement-disk only, never
  the original NVMe) or manual untar of `system.tar.xz` plus `home/`; no in-place
  downgrade. Unverified items listed explicitly: live backup is non-atomic, no
  full restore boot test after the fix, Secure Boot untested.
- `docs/smoke-tests.md`: add a `## Ubuntu 26.04 Upgrade` section with grouped
  Action/Expected entries: `python3 -B -m unittest tests/test_ubuntu_upgrade.py`
  passes; `ubuntu-upgrade preflight --stage backup --json --plain` on this
  machine parses; `ubuntu-upgrade sources restore --dry-run` needs no root;
  `ubuntu-upgrade backup` without sudo exits 3 naming sudo.
- `README.md`: add one command-table row for
  `./scripts/executable_ubuntu-upgrade` linking `docs/ubuntu-upgrade.md`.
- Done-check: `grep -c ubuntu-upgrade docs/ubuntu-upgrade.md docs/smoke-tests.md README.md`
  reports a nonzero count for each file.
- Commit: `docs: add ubuntu-upgrade runbook and smoke checks`.

## Card `run-upgrade` (operator, not handoff-sa)

Kevin runs every sudo command in his own terminal; the orchestrator records
command evidence and ticks the plan. No worker edits code here. Logs:
`/mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/` for command output
files created by `ubuntu-upgrade`; the backup bundle `<MM-DD-YY>` as printed.

1. `fusermount3 -u /mnt/pixel-9` (user) and `systemctl --user stop yt-xqc-sync.service`.
2. `~/scripts/ubuntu-upgrade preflight --stage backup --plain` → ready.
3. `sudo ~/scripts/ubuntu-upgrade backup --dry-run` → backup-pc preview.
4. tmux: `sudo ~/scripts/ubuntu-upgrade backup` → `BACKUP COMPLETE: /mnt/usb-8tb/ubuntu-26-upgrade-backup/<date>`.
   Verify `COMPLETE`, `manifest.json` (`coverage: full-system`, `consistency: live-nonatomic`),
   `warnings.json` reviewed, `SHA256SUMS` present (hash check runs inside backup).
5. `~/scripts/ubuntu-upgrade inventory --output /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/inventory`
   and `~/scripts/ubuntu-upgrade sources save --output /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/sources`.
6. `sudo apt update && sudo apt full-upgrade` (Kevin), then `sudo apt autoremove`
   only if it removes no needed driver, then reboot. Confirm `uname -r` shows
   the new 6.8.0-163 (or later 6.8) kernel and GDM/i3 login works.
7. `~/scripts/ubuntu-upgrade preflight --stage upgrade --plain` → ready.
8. tmux: `sudo do-release-upgrade` (Kevin; accept defaults; the upgrader may
   prompt to disable third-party sources — yes). Wait for completion and reboot.
9. `~/scripts/ubuntu-upgrade sources restore --snapshot /mnt/usb-8tb/ubuntu-26-upgrade-backup/pre-upgrade-state/sources --dry-run`
   review diff, then `sudo ~/scripts/ubuntu-upgrade sources restore --snapshot DIR`,
   then `sudo apt update`.
10. `~/scripts/ubuntu-upgrade postflight --plain`. If GDM or i3 fails, run
    `sudo /usr/local/sbin/login-rescue` with Kevin. If NVIDIA fails, check
    `apt-cache policy nvidia-driver-580` and reinstall `nvidia-driver-580`
    from the Ubuntu archive with Kevin; do not enable the `ubuntu2204` CUDA
    repo on 26.04.
11. Record here: bundle path, `manifest.json` fields, kernel after first
    reboot, `do-release-upgrade` exit, postflight JSON, sources-restore JSON,
    any problems and fixes. Tick the checklist boxes.
- Done-check for the evidence: `grep -q 'VERSION_ID="26.04"' /etc/os-release && ~/scripts/ubuntu-upgrade postflight --expect 26.04 --quiet`
  exits 0, and this plan contains the pasted postflight JSON.
- Commit: `docs(plan): record ubuntu 26.04 upgrade evidence`.

## Card `backup-pc-26`

Goal: `backup-pc backup` and restore verification accept Ubuntu 24.04 and
26.04 sources, and the manifest records the source's real `VERSION_ID`.

Owned files: `scripts/executable_backup-pc`, `tests/test_backup_pc.py`,
`docs/backup-pc-quickstart.md`, `docs/backup-pc-recovery.md`, `README.md`.
Forbidden: all other files.

Contract:

- Module constant `SUPPORTED_VERSIONS = ('24.04', '26.04')` and
  `def supported_version(release)`: parse `^ID=ubuntu$` and `^VERSION_ID="?([0-9.]+)"?$`
  from os-release text; raise `BackupError('Only Ubuntu 24.04 and 26.04 sources are supported.')`
  when `ID` differs or the version is not in `SUPPORTED_VERSIONS`; return the
  version string.
- `source_preflight` uses `version = supported_version(release)` and includes
  `'version': version` in its returned dict; `backup()` sets manifest
  `'version': meta['version']` instead of the literal `'24.04'`.
- `validate_system_metadata(release, fstab, crypttab, elf)` uses
  `supported_version(release)` instead of the 24.04 regex.
- `verify_bundle`: manifest required keys stay
  `schema=2, coverage=full-system, storage=compressed-system+browsable-home,
  architecture=amd64, os=ubuntu, boot=uefi`; separately require
  `manifest.get('version') in SUPPORTED_VERSIONS`; after `inspect_archive`,
  require that the archive's detected version equals `manifest['version']`
  (make `inspect_archive` return the detected version, e.g. add `version` to
  `validate_system_metadata` return or re-read `etc/os-release` there).
- Update the argparse description and RECOVERY text mentioning `24.04` to
  `24.04 or 26.04`. Docs mention both releases and that 24.04 bundles remain
  restorable.
- RED: add `test_supported_versions`: `supported_version` returns `24.04` and
  `26.04`, rejects `22.04`, `25.10`, missing `VERSION_ID`, and non-Ubuntu ID;
  fixture variant with `VERSION_ID="26.04"` constructs a manifest with
  `version:'26.04'` and `verify_bundle` accepts it while a 26.04 archive
  claiming `version:'24.04'` is rejected; 24.04 fixture still passes. Confirm
  the new tests fail before the implementation.
- Done-check: `python3 -B -m unittest discover -s tests -p 'test_backup_pc*.py'`
  prints `OK` (includes `test_backup_pc_vm.py`).
- Run `refresh-config scripts/executable_backup-pc`; verify
  `cmp scripts/executable_backup-pc ~/scripts/backup-pc` exits 0.
- After the card, ask-user dry run on the upgraded machine:
  `sudo ~/scripts/backup-pc backup --live --source-root / --destination /mnt/usb-8tb/sys-backup --dry-run`
  → `Dry run complete; no files or disks changed`.
- Commit: `feat(backup-pc): accept Ubuntu 26.04 sources`.

## Risks and rollback

- Live backup is `live-nonatomic`; stop write-heavy apps and `yt-xqc-sync`.
  Bundle is unencrypted and holds credentials; keep the drive safe.
- `backup-pc restore` is replacement-disk only: it refuses the recorded source
  NVMe. A failed upgrade is recovered onto a spare disk from a live USB.
  In-place downgrade is unsupported.
- 26.04 GDM may not offer the i3 session; `login-rescue` reverts the login
  screen. NVIDIA 580 is the last Pascal branch; keep it from the archive.
- `sources restore` can re-enable a third-party repo that does not publish
  `resolute` (Signal `xenial`, Brave `stable`, CUDA skipped). If `apt update`
  reports a missing `Release` file, disable that source with
  `sudo apt-add-repository -r` or the `.sources` `Enabled: no` line and record it.
- Rollback of repo work: revert the card's commit (`git revert <sha>`) and the
  plan tick in a new commit; never rewrite the pre-existing dirty files.
- Sudo password required: no agent can run steps 6-10.

## Verification plan

Automated per card: unittest commands above, `bash -n scripts/executable_backup-pc`,
`--help` exit 0, unknown flag exit 2, `--plain` ASCII and `--json` parse assertions in
the new tests. Manual final evidence: bundle `COMPLETE`, manifest fields,
postflight JSON in this plan, `git diff --check`. Not verified without
hardware: full restore boot on a spare disk and Secure Boot.

## Progress and evidence

- 2026-12-31: plan and prompt written; baseline `27956d18`; all cards unchecked.
  Pre-existing dirty state listed above; none touched.
- Lookup before fixing restore confirmation:
  `postmortem_memory.py search "restore confirmation stdin heredoc"` returned
  `local-backup-restore-stdin-confirmation` (confirmed mechanism, code-only
  verification, unresolved) matching `docs/postmortem/2026-11-02-restore-confirmation-stdin.md`.
  Applicability: same heredoc launcher, so card `restore-tty` tests the pty path
  and the fallback.
- Card `restore-tty` done, commit `0f9ea6fa` (7 owned files, no push by worker).
  Done-check `python3 -B -m unittest tests/test_backup_pc.py` → `OK`, 53 tests;
  `bash -n scripts/executable_backup-pc` → 0; `cmp scripts/executable_backup-pc
  ~/scripts/backup-pc` → 0 after `refresh-config`.
  Deviation from the plan snippet: `open('/dev/tty','r+')` fails with
  `io.UnsupportedOperation: File or stream is not seekable` on a tty, so
  `confirm()` uses `os.open(O_RDWR)` plus `os.write`/`os.read`; `TTY_PATH`,
  `input(prompt)` fallback and EOF/KeyboardInterrupt handling unchanged, and the
  pty and fallback tests cover both paths.
  Extra owned-file fix: `test_exclusion_lists_match_standalone_policy` read
  `txt/exclude-dirs-backup.txt.tmpl`, removed in `d4edd1c5`; repointed to the
  byte-identical `txt/exclude-dirs-backup.txt` so the done-check can pass.
  Reference markdown marked resolved; `sources.json` untouched and still dirty.
- Card `ubuntu-upgrade-check` done, commit `f68f13e1` (2 owned files). Done-check
  `python3 -B -m unittest tests/test_ubuntu_upgrade.py` → `OK`, 13 tests; `--help`
  → 0; unknown flag and bad `--stage` → 2; no subcommand → 2.
  Deviation: `refresh-config` refused the install because `sync-paths` is an
  exact allowlist, so orchestrator commit adds only
  `"scripts/executable_ubuntu-upgrade"` to `sync-paths`; `test -x
  ~/scripts/ubuntu-upgrade` → 0 and `cmp` against the repo file → 0.
  Live-machine `preflight --stage backup --plain` → 3 with the single expected
  blocker `stale FUSE mount: /mnt/pixel-9 (fuse.jmtpfs)`; `--stage upgrade` → 3
  (no bundle, 312 upgradable); `postflight` → 3 (`release` 24.04, plus
  `grok-bot.sources` reported disabled for review). Read-only, no disk change.
  `findmnt -T` returns a stacked `systemd-1 autofs` row above the real
  `/dev/sdc1 ext4` mount, so `mount_info` keeps the last non-autofs row; without
  it the destination check fails falsely.
- Orchestration note: shuffle-crossing session committed under
  `f559295b fix(gh-publish): ...` swept this plan's `restore-tty` tick and
  evidence into that commit. Content is correct and pushed; history not rewritten.
- Card `ubuntu-upgrade-backup` done, commit `84174f07` (2 owned files, +811/-27).
  Done-check `python3 -B -m unittest tests/test_ubuntu_upgrade.py` → `OK`, 30
  tests; `--help` → 0; unknown flag and bare `sources` → 2; `git diff --check` →
  0; `bmoi scripts/executable_ubuntu-upgrade` → 0 and `cmp` against
  `~/scripts/ubuntu-upgrade` → 0.
  Live read-only checks: `inventory --output .../uu-inventory` → 0 (8 files,
  3817 package rows), `sources save` → 0 (16 files, ledger verifies),
  `sources restore --dry-run --apt-root <temp>` → 0 (ASCII, 13 `would write`,
  2 `would skip`, temp destination never created), `backup --dry-run` as
  non-root → 3 with `sudo required: sudo ubuntu-upgrade backup`.
  Deviations recorded: dry run exits 0 with `bundle: null` instead of 3 (real
  `backup-pc` dry run prints `Dry run complete` and no `BACKUP COMPLETE`);
  documented test hook `UBUNTU_UPGRADE_ASSUME_ROOT=1` bypasses only the sudo
  gate; root gate is skipped when `--apt-root` is not `/etc/apt` so tests can
  write a temp root; `--quiet` also hides dry-run diff lines.
- Card `ubuntu-upgrade-docs` done, commit `9c807d8d` (3 owned files, +260).
  `docs/ubuntu-upgrade.md` runbook (227 lines), `docs/smoke-tests.md`
  `## Ubuntu 26.04 Upgrade` (5 grouped entries), one README row.
  Done-check `grep -c ubuntu-upgrade docs/ubuntu-upgrade.md docs/smoke-tests.md
  README.md` → 13 / 7 / 1; `git diff --check` → 0; `python3 -B -m unittest
  tests/test_ubuntu_upgrade.py` → `OK`, 30 tests. No `refresh-config` needed
  (repo docs only).

## Review notes

- `dot_agents/skills/postmortem-memory-fix/sources.json` is already modified
  before this plan. Card `restore-tty` updates only the reference markdown;
  regenerate the ledger source hash in its owning session or a follow-up after
  that dirty file is settled.
- Plan/prompt committed before cards; each card commit carries code and its
  tests; the orchestrator commit after each card carries the plan evidence.

## Worker prompt

1. **Target**: a fresh `handoff-sa` 1214 worker (`opendesign/deepseek-v4.1-flash-eco`)
   runs one card from this plan in `/home/kevin/linux-config`, main checkout,
   and commits only the card's owned files.
2. **Success Criteria**: the card's Done-check command prints its expected
   output; `git show --stat HEAD` lists only owned files; report names status,
   files, commands with exit codes, risks.
3. **External Context**: this plan file (loaded), the card's owned files and
   `AGENTS.md`/`references/cli-and-shell.md` (referenced), `prompts/ubuntu-upgrade.md`
   (template), `tests/test_backup_pc.py` and `tests/test_ubuntu_upgrade.py`
   (check files). Dirty files listed under Protected dirty state are out of
   scope.
4. **Optimized Prompt**: the shared template and per-card launch commands live
   in `prompts/ubuntu-upgrade.md`; the template is exactly
   `Read plans/ubuntu-upgrade.md. Do card {{card}} only. Report status, files, commands with exit codes, risks.`
5. **Adapter Notes**: `handoff-sa` sends that sentence verbatim with `opencode run -m opendesign/deepseek-v4.1-flash-eco`
   and appends `Previous attempt failed: <note>` on retry; workers do not push.
6. **Eval Set**: per-card done-check plus orchestrator review: owned-file list
   match, done-check rerun, `--plain` ASCII / `--json` parse tests, no staged
   protected files.
7. **Optimization Log**: depth tweaks kept: measured machine facts (313
   upgradable, stale `/mnt/pixel-9`, release strings), testability overrides,
   exact source rewrite rules from `DistUpgradeController.py`; skipped heavy
   `gh-prior-repos`; rejected scope: unattended upgrade, in-place downgrade.
8. **Residual Risks**: live backup non-atomic; replacement-disk-only restore;
   GDM/i3 and NVIDIA behavior on 26.04; sudo steps unexecuted by agents.
