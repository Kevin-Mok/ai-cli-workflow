# bmoi preflight checks

These results cover the existing installation and the public program at `0b9ba17`.

| Claim | Verdict | Evidence |
| --- | --- | --- |
| A fresh clone builds and passes tests | Verified | Installed in a temporary folder with `BMOI_DEST`. Blood ran 98 tests and pytest ran 31. Both exited 0. |
| The former build script is recoverable | Verified | `git show bb477d36^:scripts/executable_build-bchez` reads its tracked contents. Any local-only edits remain unknown. |
| Managed file templates match live files | Verified | All eight entries from the files and symlinks catalog matched both render methods and live bytes. Scoped `refresh-config --dry-run --plain` checked eight files and exited 0. |
| The sample differences are active sync conflicts | Rejected | All three belong to the 417 exclusions. Scoped dry runs returned 1 for unmanaged targets. |
| The plain catalog lists only `sync-paths` and needs no `chezmoi` | Verified | bmoi `fa4aaf5`: `blood test` 94 pass and pytest 59 pass with no `chezmoi` on `PATH`. The installed build's dry-run checked 1,195 files and exited 0. |
| An unsafe, duplicate, templated, header-only or unknown-attribute entry is refused | Verified | Unit and end-to-end tests name the file and line. |
| Records from the previous build still count as baselines | Verified | Unit and end-to-end tests load a state whose records carry `rendered`. The scoped live run kept 1,195 records. |
| The watcher syncs both directions in about a second | Verified | Live probes: repo to live 0.44 s, live to repo 1.37 s. Ten quick saves ended matching. |
| A branch switch and git operation markers pause syncing | Verified | Off main, a repo edit changed nothing live; it synced after returning to main. |
| The service survives a crash, a restart and a logout | Verified | `systemd-service.py test` all rows PASS; UnitFileState=enabled, Linger=yes. |
| Idle CPU stays under 1% | Verified | 0.74% over 60 s of `CPUUsageNSec` with a 1,197-file catalog. |
| A hung watcher is restarted by the health probe | Verified | Probe exits 0 fresh and 1 stale; the 30 s health timer does not restart a healthy unit. |
| Setup and refresh run without chezmoi | Verified | `refresh-config` has no fallback and `rf --chezmoi` exits 2 from bmoi; a missing bmoi names `build-bmoi`; `setup-dotfiles` runs the plain scripts. |
| Seven helper scripts still call chezmoi | Open | `setup-second-brain-timer`, `setup-second-brain-sessions-timer`, `second_brain/paths.py`, `second_brain/config_snapshot.py`, `sync-design-skills`, `skills-update`, `migrate-ai-cli-workflow`, plus `setup-st.sh` for an excluded template. Listed in `plans/bmoi.md`; chezmoi stays installed for rollback. |
| The vetted-skills calibration matches the live inventory | Open | `tests/test_vetted_skills.py` fails on committed drift (114 rows against 112 expected) and live Higgsfield skills missing from the snapshot. Not caused by this migration. |
