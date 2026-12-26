# bmoi: plain dotfiles, auto-synced, no chezmoi

## Context

Kevin uses one PC. The repo should just hold local dotfiles and apply each change as it is made. The program is renamed from `bchez` to **`bmoi`** and moves to its own public GitHub repo, `Kevin-Mok/bmoi`. The dotfiles stay in `linux-config`. Chezmoi parity and the overnight worker run are **dropped**; nothing was started.

Today `rf` runs `bchez`, which still calls chezmoi to list files, render about 25 templates and seed its state. It also copies folders that are not dotfiles, such as `docs/` and `plans/`, into the home folder.

**Decided by Kevin:** a background service syncs copies in both directions, and live edits win.

## Result

- Save a dotfile in the repo or in the home folder, and the other copy matches within about a second.
- `rf` still works by hand and still reloads fish shortcuts.
- `chezmoi` is not called by `rf`, the service or any script they run.
- `bchez` becomes `bmoi`, with less code.

## Two repos

| Repo | Holds |
|---|---|
| `Kevin-Mok/bmoi`, public, MIT, checkout `~/coding/blood/bmoi` | The Blood program, its tests, build script, example service file, README |
| `linux-config`, as now | Dotfiles, `sync-paths`, the `rf` fish function, the live service file, `build-bmoi` (builds from `~/coding/blood/bmoi`) |

`bmoi` has nothing about Kevin's machine built in. It reads the dotfiles folder from `--repo`, then `~/.config/bmoi/config.toml`, and fails with a clear message if neither is set.

## What is synced

- Files keep their names: `dot_`, `private_`, `executable_` and `symlink_` still mean the same, so there is no mass rename.
- One new file, `sync-paths`, lists what syncs: `dot_*`, `private_dot_calcurse`, `aliases`, `scripts`, `txt`. `!` lines exclude, replacing `.chezmoiignore`.
- `docs`, `plans`, `tests`, `benchmarks`, `prompts` and `vendor` stop syncing. **Copies already in the home folder are left alone.** Before finalizing the list, search live scripts and config for uses of those home copies; anything used stays in the list.

## Steps, one commit each

1. **`rename-bmoi`**
   - Create `~/coding/blood/bmoi` with **fresh history**, not a copy of `linux-config` history. Copy in `tools/bchez/*` and `tests/test_bchez.py`, and rename the package, messages and tests.
   - Add `README.md` (what it does, what it does not do, install, that Blood is pre-alpha), `LICENSE`, and a credit to chezmoi for the file-naming scheme.
   - Replace personal paths and examples in code and tests. Run the privacy check and read the full file list **before** creating the public repo. Then create it and push `main`. Its `origin` is the new repo; `linux-config`'s `origin` does not change.
   - In `linux-config`: `build-bchez` becomes `build-bmoi`, `rf` calls `bmoi`, and `tools/bchez` and its test are deleted once the new repo builds from a fresh clone.
   - State moves to `~/.local/state/bmoi/`. On first run `bmoi` copies `~/.local/state/bchez/state.json` if it has none of its own. Test this first: without the old records it cannot tell which side changed.
   - Remove `~/.local/bin/bchez` only after `bmoi --dry-run` matches `bchez --dry-run` and a live `rf` works. Old backups stay where they are.
2. **`flatten-templates`**
   - Replace each `.tmpl` with the file it renders to on this PC, and drop the suffix. `cmp` each one against `chezmoi cat` and the live file. A live file that differs is reported, not overwritten.
   - `msmtp`, `neomuttrc` and calcurse `caldav/config` hold private mail and calendar values, and **this repo is public**. Keep them live only: remove the three templates from Git, add their paths to `.gitignore` and to the exclusions.
   - Scan every rendered file for private values before staging. A file that has any gets the same live-only treatment.
   - Old machine branches (`x1-carbon`, `nzxt`, termux) disappear from the files but stay in Git history.
3. **`plain-catalog`** (tests first)
   - `catalog.blood`: list files from `sync-paths` and the existing `names.blood` decoder. Remove the `managed`, `cat` and `source-path` calls. The dotfiles path comes from `--repo` or the config file.
   - `repo.blood`, `main.blood`: remove template rendering. `state.blood`: remove the chezmoi seeding. The state file from step 1 stays in use.
   - A missing or unreadable state file must not make old files look like live edits: files that differ with no record are reported, and nothing is written.
   - An unknown attribute or a leftover `.tmpl` is an error naming the file.
4. **`setup-script`**
   - `scripts/executable_setup-dotfiles` runs the five existing `run_` scripts, now ordinary scripts under `scripts/setup/`, and clones or updates the `higgsfield` repo. It is run by hand on a new install, not on every sync.
   - `link-claude-skills` is the exception: it runs after every sync today, so it still runs when a file under `dot_agents/skills` changes.
5. **`auto-sync`** (tests first)
   - `bmoi watch`: uses Blood's `pkg/watch`. If that proves unreliable in the tests, scan every 2 seconds instead; an idle scan takes 0.08 s.
   - Wait for 300 ms of quiet, then sync. Ignore its own writes. Take a lock, so `rf` and the service never write together.
   - Pause while the repo is not on `main`, or a rebase, merge or `index.lock` is present. Worktrees are never watched.
   - `dot_config/systemd/user/bmoi-watch.service`: restarts on failure. A sync failure is logged and sends one desktop notification, not one per attempt.
   - The service never commits or pushes.
   - Fish shortcuts: an open shell cannot be changed from outside. The service regenerates them; new shells pick them up, and `rf` reloads the current one.
6. **`remove-chezmoi`**
   - Delete `.chezmoiignore`, `.chezmoiexternal.toml.tmpl`, `refresh-config-chezmoi.fish` and the `--chezmoi` fallback.
   - Update the scripts that call chezmoi: `setup-design-skills-timer`, `setup-second-brain-state`, `setup-st.sh`, and the hint in `fm-verify-keys`. Delete `setup-termux-agents.sh` only if Kevin agrees; otherwise leave it.
   - Update `AGENTS.md`, `README.md`, `docs/user/refresh-config-testing.md`, `tasks/lessons.md` and affected tests. Save this plan as `plans/bmoi.md`.
   - Leave the chezmoi program and `~/.config/chezmoi` installed. They hold the private values and are the way back.

Use one eco worker in sequence. The December 24 managed-only decision below supersedes the earlier directions to remove excluded templates.

Program changes in steps 3 and 5 are committed and pushed in `bmoi`; dotfile, `rf` and service changes in `linux-config`.

## Verification

- `gh repo view Kevin-Mok/bmoi --json visibility,licenseInfo` shows public and MIT, and a fresh clone builds and passes its tests.
- `blood test`, and `tests/test_bmoi.py` rewritten to run with **chezmoi off `PATH`**.
- Before step 3 goes live: `bmoi --dry-run` lists no unexpected file, and the new file list differs from `chezmoi managed` only by the folders dropped on purpose.
- Live, with throwaway probe files: repo edit reaches home; home edit reaches the repo; both edited keeps the live one and backs up the other; a branch switch changes nothing live; ten quick saves end with matching files.
- The service stays up across a restart and uses under 1% CPU when idle.
- `rg chezmoi` over `dot_*` and `scripts` finds only comments and history.

## Risks

- **Bad edits go live at once**, including an agent's half-finished one on `main`. Every overwritten file is backed up, as now, and `systemctl --user stop bmoi-watch` stops it.
- **Publishing is hard to undo.** Copies of a public repo can outlive a delete, so the privacy check comes before the repo is created.
- **Private data in a public repo.** Live edits now reach the working tree unasked. If a program writes a token into a synced file, the next commit could include it. The service refuses to copy a file into the repo when it matches common token patterns, and notifies instead. The normal pre-push privacy check still applies.
- **Deletes are not synced**, in either direction, as today.
- **Rollback:** stop the service, revert the commits, run `build-bchez` from the reverted tree. The old state file is kept for this.

## Not touched

Other sessions' uncommitted files, and the uncommitted `opencode.json` import.

## Progress

- [x] `rename-bmoi`: public repo created, a fresh clone builds, 98 unit and 31 end-to-end tests pass. The copy of the old records is done by `build-bmoi`, not by the program, so the public code knows nothing of its old name.
- [x] `flatten-templates` (managed files only)
- [x] `plain-catalog`: bmoi `fa4aaf5`, 94 unit and 59 end-to-end tests pass, installed and live.
- [x] `setup-script`: `scripts/executable_setup-dotfiles`, run by hand after the first sync. Real run exit 0 at 22:49.
- [x] `auto-sync`: `bmoi watch` and `bmoi-watch.service` are live; probes and service test pass.
- [x] `remove-chezmoi` (files, fallback and docs): the five run scripts, `.chezmoiignore`,
  `.chezmoiexternal.toml.tmpl` and the chezmoi fish fallback are gone; `bmoi` is the only
  sync path and chezmoi stays only as rollback. Unconverted callers are listed in README.

## December 24 preflight review

- [x] Verified the old build script in Git and the public build from a fresh clone. See [checks](../.harness/bmoi/checks.md).
- [x] Compared managed file templates with the live files without writing them. All eight matched. The [incident report](../docs/postmortem/2026-12-24-bmoi-preflight.md) explains why the three handoff examples failed.
- [x] Kevin confirmed that all 417 preserved targets stay excluded. Only managed files may migrate. Keep the fifteen excluded templates outside the sync path and leave their live copies untouched. Use an explicit allowlist to prevent accidental imports.

The old catalog returned 1,224 files and links under the proposed roots, including 32 ignored by Git. Compare target sets using JSON and NUL-delimited Git paths. One tracked name contains a newline. A scan for direct home-folder references in managed live scripts and config found no dependency on the six directories to be dropped. Check generated and indirect paths before enabling watch.

The existing binary, service configuration and live dotfiles stay in place during the review. The separate incident records and OpenCode changes remain outside this milestone.

### Managed template verification

- Flattened only the eight managed templates whose render already equalled the live file: `dot_Xresources`, `dot_claude/CLAUDE.md`, `dot_config/chezmoi/chezmoi-template.toml`, `dot_config/fish/functions/cd.fish`, `dot_config/i3blocks/i3blocks-4k.conf`, `dot_local/share/applications/vesktop.desktop`, `scripts/executable_xmodmap-custom`, `txt/exclude-dirs-backup.txt`.
- At this step the other 19 templates, including the three private mail/calendar ones, are untouched and hash-identical to before. Live copies of the eight are untouched and still byte-identical.
- `sync-paths` is an exact JSONL allowlist. Line 1 is `{"default":"deny","format":"exact-allowlist","exclude_preserved_targets":417}`; the 1,195 following lines are JSON-escaped, sorted source-relative managed paths (files and symlinks) under `dot_*`, `private_dot_calcurse`, `scripts`, and `txt`.
- Allowlist reconciliation: 1,224 managed files and links under the four roots minus 29 Git-ignored benchmark workspace files that carry live host/tailnet/path data. The three safe generated `CLAUDE.md` blocks stay included. Default deny keeps all 417 preserved targets out, and the list contains no `.tmpl` or private mail/calendar/SSH/age paths.
- `aliases` has no managed entries, so it is absent from the allowlist despite the earlier root list.
- `.gitignore` gained one line, `!/dot_claude/CLAUDE.md`, so the flattened public Claude instructions remain trackable; the existing `CLAUDE.md` rule still ignores generated blocks.
- Step 3 parser contract: first line a JSON object requiring `default: deny`; every later line a JSON string source-relative path; only listed paths sync.
- A temporary verification script failed before the change and passed all 46 checks after it, covering excluded-template hashes, render hashes, live hashes, allowlist set equality against `chezmoi managed`, and the gitignore exception.

### December 24 plain-catalog result

- bmoi `fa4aaf5` is pushed: 94 unit and 59 end-to-end tests pass with no `chezmoi` on `PATH`. See [checks](../.harness/bmoi/checks.md).
- Installed at 22:34 with `build-bmoi`. A scoped live `refresh-config --plain ~/.Xresources` exited 0 and changed no bytes. The full dry-run checks 1,195 files, exits 0 and writes nothing.
- The state file now holds 1,195 records in the new format. Records from the previous build still load, which unit and end-to-end tests now pin.
- Decisions: a `sync-paths` file with no path lines is refused with exit 1. `~/.config/bmoi/config.toml` is a live file only; it is not tracked and not in the allowlist.
- Rollback: stop any watcher, restore the two files in `~/.local/state/bmoi/rollback/20261224T2235-plain-catalog/` (`bmoi-0b9ba17` and `state.json.pre-plain-catalog`), or revert `fa4aaf5` and run `build-bmoi`.
- Open: one dry run ignored `--repo` and refused to sync. The cause is unknown and it did not reproduce in 2,780 runs. See the [incident](../docs/postmortem/2026-12-24-bmoi-oneoff-missing-repo-argument.md).

### December 24 setup-script result

- `scripts/executable_setup-dotfiles` runs five plain scripts under `scripts/setup/`, then updates the Higgsfield repo. The first real run exited 0 in 65 s. The second skipped the three unchanged steps.
- The synced copies under `~/scripts` are the executable ones. Git tracks `executable_` files as `100644`, so the new code calls `~/scripts/link-claude-skills` and `~/scripts/claude-plugins-sync` and falls back to `bash` on the checkout copy.
- `refresh-config` links Claude skills only when a file under `~/.agents/skills` is newer than `~/.local/state/bmoi/link-claude-skills.stamp`. A refresh takes about 0.3 s, or 1.0 s when it links.
- The five `run_` originals and `.chezmoiexternal.toml.tmpl` are untouched until step 6.
- Open nit: `run_onchange` reports a missing input only when it is the last one.

### December 24 auto-sync result

- bmoi `3f7bb0a`: `bmoi watch` scans every second, waits 300 ms of quiet, syncs under the state lock, reloads `sync-paths` and refuses token-shaped live edits.
- `bmoi-watch.service` is enabled, linger is on, and a 30-second health timer restarts a hung watcher through `~/scripts/bmoi-watch-healthcheck`.
- Live probes with a throwaway listed file: repo edit to live 0.44 s; live edit to repo 1.37 s; both edited kept the live one and backed up the repo copy; a branch switch changed nothing live; ten quick saves ended matching; idle CPU 0.74%.
- `systemd-service.py test` passed every row: crash restart, no crash loop, healthy after restart, restart from `systemctl`, enabled, linger, health timer armed.
- The first install armed a shell health command the tool ran as a broken command array; a tracked probe script replaced it. See the [incident](../docs/postmortem/2026-12-24-bmoi-watch-health-command.md).

### December 24 remove-chezmoi result

- Deleted `.chezmoiignore`, `.chezmoiexternal.toml.tmpl`, `dot_config/fish/functions/refresh-config-chezmoi.fish`, the five `run_` originals, and `tests/test_refresh_config_function.sh`. Removed the live function leftover and its allowlist line; the allowlist is 1,197 entries.
- `refresh-config` has no `--chezmoi` path. `rf --chezmoi` now exits 2 from bmoi. A missing bmoi names `build-bmoi`.
- Converted `setup-design-skills-timer` (plain target mapping, `bmoi` apply), `setup-second-brain-state` (repo fish config), `fm-verify-keys` (hint), `sync-vetted-skills` (constant source list) and the Termux usage text.
- `setup-st.sh` keeps `chezmoi execute-template` because `dot_config/st/config.def.h.tmpl` is an excluded template with `{{ if eq .chezmoi.hostname ... }}`.
- Follow-ups that still call chezmoi: `setup-second-brain-timer`, `setup-second-brain-sessions-timer`, `second_brain/paths.py`, `second_brain/config_snapshot.py`, `sync-design-skills`, `skills-update`, `migrate-ai-cli-workflow`, and the `install-ethernet-watchdog` mention.
- Unrelated drift: `tests/test_vetted_skills.py` fails on calibration and live-inventory drift (114 rows against 112 expected, a date, and Higgsfield skills missing from the snapshot). Not caused by this step; it needs a calibration pass.
