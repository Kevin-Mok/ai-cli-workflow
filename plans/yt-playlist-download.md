# ExecPlan: yt-dl playlist downloads

## Purpose And Observable Outcome

`yt-dl` gains an opt-in `--playlist` mode that downloads every listed video
of a YouTube playlist, and an opt-in `--srt` mode that saves best-effort
English subtitles beside each video. Playlist mode reuses the exact
single-video best-quality selection and per-video verification, printing
one absolute media path per verified video to stdout in playlist order.
Then use the updated command to download the user's playlist
(`PLIHzwTND2wyI`, "Roblox Vibe Coding", 12 listed entries, ~9.5 h of video)
with subtitles into `/mnt/usb-8tb/yt/xqc-vibe-coding`.

## Current Context And Scope

- Source: `scripts/executable_yt-dl` (chezmoi source; installed as
  `~/scripts/yt-dl` from this repo, verified via `chezmoi source-path`).
- Existing behavior: single video only; `video_url` rejects playlist-only
  URLs and strips `list=` from watch URLs; strict per-video quality
  verification against fresh metadata (any extractor warning is fatal).
- Tests: `tests/test_yt_dl.py` (offline CLI contract), `tests/test_yt_dl_quality.py`
  (real yt-dlp selector, skips without the Python package), `tests/test_yt_dl_chezmoi.py`
  (install naming).
- Docs: `docs/yt-dl.md` (usage), `docs/smoke-tests.md` (manual checks),
  `README.md` one-liner. `docs/smoke-tests.md` and `README.md` carry
  unrelated pre-existing dirty edits; only task hunks may be staged.
- Environment verified: yt-dlp updated 2026.10.26 → 2026.12.06 during this
  task (see incident below), ffmpeg/ffprobe/node present;
  `/mnt/usb-8tb/yt` writable, 4.5 T free.
- Playlist reality: flat listing reports 12 entries matching
  `playlist_count` 12, with benign warning "1 unavailable video is hidden";
  listed entry #12 `8H6lWUq6MPY` is unavailable (no title/duration), so a
  full run is expected to verify 11/12 and record 1 failure.

## Assumptions And Settled Decisions

1. `--playlist` and `--srt` are explicit opt-in flags. Default
   single-video behavior is unchanged (existing tests unmodified in
   expectation).
2. With `--playlist`, accepted URL forms: `youtube.com/playlist?list=<ID>`
   or any accepted video URL form carrying a `list=` parameter; both
   canonicalize to the playlist URL. Without the flag, playlist-only URLs
   stay rejected but the error suggests `--playlist`.
3. Playlist listing uses `--flat-playlist --dump-single-json`. If the
   reported `playlist_count` differs from the listed entries, the run
   fails instead of silently downloading a subset.
4. Each entry reuses the unchanged per-video pipeline: full metadata fetch
   for naming, `bv*+ba/b` with `--format-sort res,fps
   --format-sort-force`, `--no-overwrites`, then the strict
   `verify_quality` check (extractor warnings stay fatal per video).
5. Listing-level yt-dlp warnings are not fatal (real playlists emit benign
   "unavailable video is hidden" notices); stderr is echoed.
6. Per-entry failures are recorded and the loop continues. Exit 0 only
   when every listed entry verified; otherwise 1 with per-entry
   `FAILED [i/N] <id>: <reason>` lines.
7. Subtitles are a separate best-effort pass after verification
   (`--skip-download --write-subs --write-auto-subs --sub-langs en
   --convert-subs srt`), never failing a verified video, and covering
   already-existing videos so `--srt` can be added to a completed run.
   Probes showed why: `en.*` matches YouTube's auto-translation variants
   (`en-de`, …), and one 429 during sub fetching failed the whole
   combined command with no video file written — so subs must not ride the
   main download, and the language is exactly `en` (auto-captions `en` and
   `en-orig` exist on these VODs, verified via `--list-subs`).
8. Files land flat in the `-o` directory, kebab-case title naming; no
   subdirectory, no JSON sidecars. Re-running is idempotent/resumable:
   a real-binary probe (jNQXAC9IVRw, existing-file rerun) confirmed
   `--no-overwrites` skips still write the `after_move:filepath` report,
   so existing files are re-verified rather than failing the entry.
9. Stdout contract: one absolute path per verified video, playlist order.
10. Non-goals: concurrent downloads, cookies, download-archive file,
    language selection beyond exact English, changing the default output
    directory.

## Ordered Implementation Checklist

- [x] Record initial state: dirty tree captured (`git status --short`),
  playlist enumerated, destination and dependencies verified.
- [x] Write this ExecPlan.
- [x] RED: extend the offline fixture in `tests/test_yt_dl.py` and add
  playlist contract tests; observed 6 failures for the expected reason
  (unknown `--playlist` → exit 2) with all pre-existing tests green.
- [x] GREEN: implement `--playlist`; all suites pass.
- [x] Add `--srt` tests first; implementation landed before a RED run was
  captured (a fixture escaping bug masked the first run), so RED was
  demonstrated post-hoc against committed HEAD: `git show HEAD:scripts/
  executable_yt-dl` rejects `--srt` with "unrecognized arguments".
- [x] GREEN for `--srt`: all suites pass (35 offline contract tests).
- [x] Live probes before committing to the full run: real n-challenge
  reproducer, duplicate-skip reporting (jNQXAC9IVRw), and subtitle
  behavior (`en.*` 429 hazard; `en` auto-captions confirmed on the target
  VODs).
- [x] Handle the live n-challenge incident: living postmortem
  `docs/postmortem/2026-12-12-yt-playlist-n-challenge.md`, installed
  yt-dlp updated to 2026.12.06, postmortem-memory finding
  `local-n-challenge-player-update` added with ledger/aliases and the
  read-only check run.
- [x] Update `docs/yt-dl.md`, `docs/smoke-tests.md`, `README.md`.
- [x] Apply with chezmoi and verify the installed `~/scripts/yt-dl`
  matches the source.
- [x] Live run: `--playlist --srt` to `/mnt/usb-8tb/yt/xqc-vibe-coding`
  (background, logged); completed Dec 12 2026 with exit 0 and
  `playlist finished: 12/12 videos verified` — the predicted unavailable
  entry #12 (`8H6lWUq6MPY`) became available again (its flat-list NA
  state was transient) and verified at 1080p60 av1+opus; 12 MKVs, 11 GB
  total. SRTs: 3 of 12 landed before YouTube's timedtext 429 rate limit
  cleared; the remaining 9 are backfilled by re-running the same command
  (skip-download re-verify plus the subtitle pass), launched after this
  run completed.
- [x] Commit focused files (script, tests, docs hunks, postmortem, ledger
  updates, this plan): the staged set was published intact but inside
  concurrent-session commit `d2ff6fe` (see the deviation note below and
  `docs/postmortem/2026-12-12-concurrent-staged-commit-mixing.md`); this
  documentation follow-up records the attribution.

## Risks, Edge Cases, Rollback

- Long download (hours): tracked background run logging to
  `/mnt/usb-8tb/yt/xqc-vibe-coding.log`; re-runs resume (probe-verified).
- Entry #1 already exists from the interrupted second run (complete 1.26
  GB MKV, unverified): the relaunch must skip-download, re-verify, and
  backfill its SRT — exactly the flow the probes validated.
- `playlist_count` semantics could differ on other playlists; mismatch
  fails loudly instead of guessing.
- Duplicate titles inside one playlist collide under `--no-overwrites`;
  documented as a known limitation.
- An organically intermittent verify-time extractor warning would fail that
  entry (strict policy); not observed in practice — the single occurrence
  was the operator process kill recorded in the postmortem — so no retry
  logic was added.
- Rollback: revert the single commit; reinstall via
  `chezmoi apply ~/scripts/yt-dl` from the previous source.

## Verification

- Offline: `python3 -m unittest discover -s tests -p 'test_yt_dl.py' -v`
  (RED before implementation, GREEN after: 35 tests).
- Selector/chezmoi: `python3 -m unittest discover -s tests -p 'test_yt_dl_quality.py' -v`
  and `... 'test_yt_dl_chezmoi.py' -v` (3 + 1 tests).
- Install: `chezmoi apply ~/scripts/yt-dl` then `cmp` installed vs source.
- Live: full playlist run with `--srt`; inspect the log for VERIFIED
  entries, `.en.srt` sidecars, the failed entry #12 with a clear reason,
  and the `playlist finished: 11/12` summary; spot-check one file with
  ffprobe.

## Progress, Evidence, And Review Notes

- Initial state captured Dec 12 2026; playlist flat listing verified with
  yt-dlp 2026.10.26 (12 entries, 1 hidden-unavailable warning, entry #12
  unavailable in-list).
- RED evidence (playlist): `python3 -m unittest discover -s tests -p
  'test_yt_dl.py' -v` → 31 ran, FAILED (failures=6); all six failures were
  the new playlist tests failing on missing `--playlist` support; every
  pre-existing test passed with the rewritten fixture.
- GREEN evidence (playlist): same command → `Ran 31 tests ... OK`;
  quality → `Ran 3 ... OK`; chezmoi → `Ran 1 ... OK`.
- `--srt` RED: post-hoc against HEAD (`unrecognized arguments: --srt`);
  the in-between test run was masked by a fixture string-escaping bug
  (real newlines inside the generated fake script), fixed and recorded
  here rather than hidden.
- `--srt` GREEN: `Ran 35 tests ... OK` plus the selector and chezmoi
  suites (`OK`).
- Live-run incident (see
  `docs/postmortem/2026-12-12-yt-playlist-n-challenge.md`): first run
  failed all 12 entries on yt-dlp 2026.10.26 (upstream n-challenge
  breakage, fixed upstream in 2026.11.23). `yt-dlp -U` → 2026.12.06;
  reproducer then returned 34 formats / best 1920x1080@60 with zero-byte
  stderr. Second run downloaded entry #1 (1.26 GB) before an operator
  process kill interrupted its verification (kill hit the metadata
  subprocess; evidence in `xqc-vibe-coding.run2-killed-2026-12-12.log`);
  no organic extractor flake was observed.
- Probes: duplicate-skip rerun on jNQXAC9IVRw still wrote
  `after_move:filepath` (resume-safe); combined sub-in-main-download
  probe failed wholesale on an `en-de` 429 with no video written (drove
  decision 7); `--list-subs` on the target VOD showed `en`/`en-orig`
  auto-captions with SRT available.
- Postmortem-memory learning: finding `local-n-challenge-player-update`
  added to `sources.json` (report SHA-256
  `8a166819266b0dab80d5152c9ea5078fb0b9f7d961b8ce5d56e0316d9a20c3b7`),
  guidance section added in
  `references/external-access-deployment.md`; `check --postmortem`
  passes with the known local-alias path-form notice that equally affects
  pre-existing registered reports.
- Install evidence: `chezmoi apply ~/scripts/yt-dl && cmp` byte-identical;
  `--help` shows `[--playlist] [--srt]`. Full `refresh-config` was
  deliberately skipped: the source tree carries ~30 unrelated dirty config
  files that a full apply would push to the live home; the target-scoped
  apply installs exactly this change.
- Live run relaunched Dec 12 2026 (background shell
  `sh_26c15d0460012OSICn4QEDin9d`, PID 816336) with `--playlist --srt`;
  final summary pending; expectation is
  `playlist finished: 11/12 videos verified` with entry #12 FAILED and
  `.en.srt` sidecars for the 11 verified videos.
- Live run completed Dec 12 2026 (exit 0):
  `✅ yt-dl: playlist finished: 12/12 videos verified`; 12 VERIFIED
  lines, 12 MKVs (11 GB) in `/mnt/usb-8tb/yt/xqc-vibe-coding`. The
  predicted entry-#12 failure did not occur: `8H6lWUq6MPY` downloaded
  with the title "xQc's Vibe-Coded Roblox Game Is Finally Ready For
  Release" and spot-checked at av1 1080p60 with opus audio, so its
  earlier flat-list NA/unavailable state was transient. SRT outcome: 3
  of 12 saved (`drains-oceans…#3`, `takes-his-slop…#4`,
  `ready-for-release`) — YouTube's timedtext endpoint 429-rate-limited
  the rest during the run (the subtitle pass warned and continued by
  design). Backfill: the same command re-run skips the 12 existing
  files, re-verifies them, and retries only the 9 missing subtitle
  fetches; launched in the background after completion.
- Backfill completed Dec 12 2026 (exit 0, 12/12 re-verified): 5 of 12
  SRTs now on disk (entries 2, 3, 4, 6, 12). The remaining 7 subtitle
  fetches all failed on `HTTP Error 429: Too Many Requests` — the
  timedtext rate limit persisted through both runs, so a later rerun
  (same command; existing files skip and only missing subs retry) is
  the recovery path once the limit cools. The "new upload" the user
  reported (`8H6lWUq6MPY`) was entry 12 itself, already on disk with
  its SRT.
- Delivery deviation (Dec 12 2026): the fully staged, guard-verified set
  was published by a concurrent session's commit `d2ff6fe` under its own
  claude status-line subject; `origin/main` already carried it, so history
  was preserved per the standing decision recorded for the first instance
  of `local-shared-index-commit-race`. Post-hoc integrity checks confirmed
  the committed content matches this plan exactly (script flags, 311/771
  ledger counts with the new finding once, doc hunks). This documentation
  follow-up commit records the attribution, registers the second instance
  against the existing finding, and appends the local lesson. Lesson for
  multi-session work: stage and commit in one tight sequence — the guard
  caught the first clobbered index, but a long stage-to-commit window
  still lost the race.
