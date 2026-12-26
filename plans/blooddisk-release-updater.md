# BloodDisk release updater

## Purpose and outcome

`blooddisk-update` installs or updates BloodDisk from its published release
archive in one command: download the archive and its SHA-256 file, verify the
digest, extract safely, swap the install folder, optionally refresh the menu
entry, and launch the app. Observable outcome: the command exits 0, the install
folder contains an executable `blooddisk` from the requested release, and a
mismatched checksum or unsafe archive stops before anything is replaced.

## Context and scope

- Reference implementation and CLI conventions:
  `dot_local/bin/executable_blooddisk` (build-from-checkout wrapper) and
  `dot_local/bin/executable_serve-web` (glyph/`--plain`/`--json` style).
- Release assets: `blooddisk-linux-x86_64.tar.gz` and
  `blooddisk-linux-x86_64.tar.gz.sha256` from `TibixDev/blooddisk`.
- Install default: `~/.local/opt/blooddisk-linux-x86_64`, override with
  `--install` or `BLOODDISK_RELEASE_DIR`.
- Non-goals: no package-manager integration, no uninstall logic, no shipping
  this script in the app archive, no changes to the checkout build wrapper.

## Settled decisions

- Python 3 stdlib only (`urllib`, `hashlib`, `tarfile`), matching the existing
  Python wrapper; no `curl`/`wget` dependency.
- Verify the digest by parsing the checksum file, so a locally renamed archive
  still verifies.
- Extract into a staging folder beside the install target and swap with
  `os.rename`, keeping a rollback copy until the swap succeeds.
- Default output carries decorative glyphs; `--plain` is glyph-free, `--json`
  is one machine line, progress goes to stderr.
- Launch by default only in an interactive terminal and when not
  `--json`/`--quiet`/`--dry-run`; `--run` forces it, `--no-run` blocks it.
- Exit codes: 0 ok, 2 usage/invalid input, 3 runtime failure, 130 interrupt.

## Implementation checklist

- [x] Record protected dirty state: skill/postmortem edits and an untracked
      `docs/postmortem/2026-12-24-...` file stay outside this commit.
- [x] RED: add `tests/test_blooddisk_update.py` and observe failures before the
      script exists (14 failures, 2 errors: script missing).
- [x] Add `dot_local/bin/executable_blooddisk-update`.
- [x] GREEN: run the test file (18 tests, OK).
- [x] Update `docs/smoke-tests.md` and the README command reference row.
- [x] Run `refresh-config` limited to the new file, then the real update once.
- [ ] Commit only this task's files and push.

## Verification

- `python3 -B tests/test_blooddisk_update.py`
- `./dot_local/bin/executable_blooddisk-update --help`
- `./dot_local/bin/executable_blooddisk-update --dry-run --plain`
- Real run against the latest GitHub release into a scratch install folder.

## Risks and rollback

- A release archive with a bad digest must never be extracted: verified before
  `tarfile` runs.
- Replacing a non-BloodDisk folder or the `~/coding/blood/blooddisk` checkout is
  refused, so a stale `--install` cannot delete source.
- Rollback: the previous folder is restored if the swap fails; the Git change is
  one new script plus tests and docs.

## Progress and evidence

- RED: `python3 -B tests/test_blooddisk_update.py` -> 14 failures, 2 errors,
  `can't open file .../executable_blooddisk-update`.
- GREEN: same command -> `Ran 18 tests`, `OK`.
- `./dot_local/bin/executable_blooddisk-update --help` -> usage line
  `usage: blooddisk-update`, exit 0.
- `--nope` -> `unknown flag: --nope`, exit 2. `--dry-run --json` -> one JSON
  object with `"dry_run": true`, exit 0.
- Real update: `./dot_local/bin/executable_blooddisk-update --no-run` ->
  downloaded 4.0 MiB, verified
  `7de896e44f4c89ad0137e2de082554a600e92e76a11fc09b78b5756ff86c3227`,
  installed BloodDisk 0.4.0 into `~/.local/opt/blooddisk-linux-x86_64`, exit 0.
- Independent check: release `.sha256` file and `sha256sum` of a fresh download
  both produced the same digest.
- Installed binary: `~/.local/opt/blooddisk-linux-x86_64/blooddisk --scan
  /usr/share/icons` printed `disk=... files=20102 ...`, exit 0.
- `refresh-config dot_local/bin/executable_blooddisk-update` -> `updated 1
  file: .local/bin/blooddisk-update`; live copy is byte-identical to the repo
  file and `blooddisk-update --help` works from PATH.

## Review notes

- Fixture-based tests build their archive locally, so the suite is offline; one
  real download was run manually for the installed release.
- The first draft crashed on `--dry-run` without `--install` because
  `Path(None)` was passed; the default install path is now resolved before use.
- `--json --run` prints the JSON object before `execv`, so machine output is
  never lost.
- Install path is deliberately outside the checkout; the existing `blooddisk`
  PATH wrapper still builds from source.
