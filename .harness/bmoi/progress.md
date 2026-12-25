# bmoi migration progress

Resume from [the plan](../../plans/bmoi.md) and [preflight evidence](checks.md). The goal is bidirectional plain-file sync with live edits winning and backups retained.

## December 24, 2026

- Confirmed the two starting commits and recovered the old build script from Git history.
- Checked the active catalog against the live files. The [comparison failure](../../docs/postmortem/2026-12-24-bmoi-preflight.md) came from asking for targets excluded by the migration rules.
- Keep private differences out of Git. Leave the separate incident report, its memory records, and the OpenCode import alone.

Kevin confirmed the 417 migration exclusions. The eight managed templates are now plain files. An exact allowlist of 1,195 paths excludes the preserved targets and 29 ignored benchmark artifacts. Next, test the plain catalog in isolation. Never apply the old renderer to live files during comparison.

The plain catalog is live. bmoi `fa4aaf5` passed 94 unit and 59 end-to-end tests on the manager's own run, and a scoped live refresh exited 0 without changing bytes. One dry run refused to start with a missing-folder message it should not print. It did not reproduce in 2,780 runs and has its own [incident](../../docs/postmortem/2026-12-24-bmoi-oneoff-missing-repo-argument.md). Next is the setup script, then the watcher.

The setup script is live. `scripts/executable_setup-dotfiles` ran for real with exit 0, and `refresh-config` now links Claude skills only when a skill file changed. Next is the watcher.

The watcher is live. `bmoi-watch.service` syncs both directions in about a second, pauses off main, and a 30-second health probe restarts a hung watcher. Idle CPU is 0.74%. The first health command was a shell string the systemd tool ran as a broken array; a tracked probe script replaced it. Next is step 6, `remove-chezmoi`.

Step 6 removed the chezmoi refresh path: the ignore file, externals template, the chezmoi refresh function, the five run scripts and their test are gone, and `refresh-config` no longer has a fallback. Four callers were converted. Seven helpers still call chezmoi and stay as a documented follow-up; chezmoi and `~/.config/chezmoi` stay installed for rollback. The migration plan is complete.
