# Retire the Python yt-dl downloader

Install bxyt 0.2.0 first. Replace only the old command with a compatibility launcher, then exercise its public interface against the Blood binary and disposable offline providers.

## Scope and decisions

Started at 26df27b4 on main. The old managed script and live copy matched. Keep all pre-existing unrelated changes outside the commit. Use a clean local clone for the pre-push rebase without stashing local edits. The scheduled sync uses the full launcher path and supplies an explicit directory. Keep its mount check, locking and schedule unchanged. Backfill uses its own code. Keep the existing default for the legacy name and let explicit output win. Direct bxyt uses its own guarded configuration. Keep credentials off stdout and stderr.

## Implementation and checks

- [x] Compare script, public tests, timed service, aliases and live deployment. Confirm launcher ownership and scoped refresh.
- [x] Exercise deprecation, forwarding, legacy defaults, plain mode, missing binary and status with an isolated fake bxyt before changing the launcher.
- [x] Replace the script with an exec into bxyt. Test the existing downloader contract against the actual new binary instead of importing Python helpers.
- [x] Update README, smoke tests and migration guide. Verify the installed launcher, review the scoped public changes for publication.

Run python3 -B -m unittest tests.test_yt_dl tests.test_yt_dl_quality tests.test_yt_dl_chezmoi tests.test_srt_backfill, shellcheck scripts/executable_yt-dl, refresh-config scripts/executable_yt-dl in Fish, compare the managed bytes and check yt-dl --plain --help. Do not run the scheduled service, access browser profiles or download personal media. Review interruption, partial failures, archive reuse, naming and known limits in the bxyt plan. Roll back by restoring this launcher from its parent revision and refreshing it before rolling back bxyt.

## Review and verification

The two isolated launcher tests failed against the Python command, which did not forward to bxyt or detect its absence. The first launcher preview placed the plain flag after the default output. Putting the default into the argument list before handling CLI_PLAIN passed both exact forwarding tests. ShellCheck exited 0. The combined offline command above then passed all 63 tests without skips. Fake extractors return title and completion reports using bxyt’s structured protocol. Selector checks still exercise real yt-dlp against synthetic metadata. Error tests check that sensitive child logs stay hidden.

The scoped refresh and byte comparison exited 0. Fish showed the warning and bxyt help with batch options. An isolated read-only check of the public NASA videos tab used a temporary archive seeded with the latest ID, a one-entry limit and a provider guard allowing only flat listings with downloads disabled. Both commands exited 0 and skipped one entry without altering the archive or printing a path. No scheduled job, personal media, browser profile or live video transfer was involved.

Milestone `refactor: forward deprecated yt-dl to bxyt` includes the launcher, tests, migration docs and this plan. Prerequisite is [bxyt 0.2.0](https://github.com/blood-stack/bxyt/commit/3373ffb) on PATH. Direct bxyt uses a separate configured default. No changes to the service, timer or archives are required.

Review prompt for Cursor: Compare the launcher and tests/test_yt_dl.py with docs/yt-dl.md. Check exact argument forwarding, the legacy default, status and stderr separation, and archive reuse. Leave unrelated work untouched.

The [delivery incident](../docs/postmortem/2026-12-28-yt-dl-delivery.md) documents a blocked cleanup command. A managed temporary clone passed rebase and cleanup checks. The tracked review ledger records no new general fix. Its targeted postmortem check reported one document and zero errors. The scoped refresh and comparison passed for both managed files. Only this report's ledger entry is staged.
