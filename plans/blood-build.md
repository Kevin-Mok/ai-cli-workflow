# blood-build: local compile for every Blood project

## Goal

One command that compiles a Blood project (or all of them) into the project's
own `./build/` folder for local testing. No install, no `~/.local/bin`, no
service restart. The command is installed for every shell plus the `bb` and
`bb-all` abbreviations.

## Decisions

- Shared script, not a per-repo copy: `scripts/executable_blood-build`, deployed
  by bmoi as `~/scripts/blood-build` (already on `PATH`).
- Defaults to `--dev` builds (fast, debug checks) and stays local. `--release`
  is opt-in.
- Reads the Blood toolchain pin from `workspace.blood` / `package.blood` and
  exports `BLOOD_TOOLCHAIN`, so a newer installed compiler does not refuse the
  checkout pin.
- Keeps a catalog of recipes for the projects that need more than one `blood
  build` (bmoi builds from `src/`, bvid fetches frozen packages, blooddisk runs
  `make setup`, banger builds two entries). Any other checkout is built with a
  discovered `entry:`.
- `--all` keeps going after a failure and exits 3 if any project failed.
- Skips the not-buildable checkouts: `bond` (stub app), `blooddisk-fork`
  (Windows preview fork), `vid-backend-blood` (superseded by `bvid`).

## Checklist

- [x] `scripts/executable_blood-build` written to the reusable-script contract.
- [x] `tests/test_blood_build.py` covers help, unknown flag, missing project,
      `--list`, `--dry-run`, `--plain`, `--json`.
- [x] `scripts/executable_blood-build` added to `sync-paths`.
- [x] `bb` and `bb-all` added to `aliases/key_aliases.tmpl`, rendered and
      `sync-shortcuts` regenerated.
- [x] README documents the command.

## Verification

- `blood-build --list`
- `blood-build --dry-run bmoi`
- real builds: `blood-build bmoi`, `blood-build bitty`, `blood-build bls`
- `blood-build --all --problem-only` style run records honest failures
  (bvid/bond libs missing, blood compiler WIP) without stopping the rest.
- `python3 -m pytest tests/test_blood_build.py`
- `check-fish-abbr bb blood-build`, `check-fish-abbr bb-all 'blood-build --all'`

## Result

- `tests/test_blood_build.py`: 17 passed (fake compiler; no real build needed).
- Real builds: `bmoi`, `bitty`, `bls` each produced `build/<name>` and exited 0.
- `--all --dry-run` plans 10 projects (radar: banger builds two entries).
- Honest failure path: `bvid` exits 3 on the missing `-lmpv` and `blood` exits 3
  on its WIP definitions; each keeps its log under
  `~/.local/state/blood-build/logs/`.
- `check-fish-abbr bb` and `check-fish-abbr bb-all` PASS.
