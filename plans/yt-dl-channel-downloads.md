# ExecPlan: yt-dl channel downloads

## Purpose And Observable Outcome

`yt-dl` accepts a YouTube channel URL (for example
`https://www.youtube.com/@xQcOW/videos`) to download recent uploads instead
of one video. `--latest N` caps the listing (default 30 for channels), and
channel mode keeps `<output>/.yt-dl-archive` in yt-dlp's
`youtube <id>` format so reruns skip already-downloaded videos even when
their titles change. Observable outcome: the command fetches only new
uploads into an existing directory and records their IDs.

## Scope And Decisions

- Source: `scripts/executable_yt-dl` (installed as `~/scripts/yt-dl`).
- Accept channel forms under YouTube hosts: `/@handle`, `/channel/<id>`,
  `/c/<name>`, `/user/<name>`, with optional `/videos`, `/shorts`, or
  `/streams`; a bare channel defaults to `/videos`. Query parameters are
  discarded.
- Channel URLs select channel mode automatically; `--playlist` keeps its
  existing playlist-only behavior. `--latest N` applies to both listing
  modes and passes `--playlist-end` to the flat listing. Channel mode
  defaults to 30 entries so a whole channel history is never downloaded.
- Archive membership is checked before each entry. A video ID is appended
  to `<output>/.yt-dl-archive` only after the file verifies, so failed or
  interrupted downloads retry. Archived entries are skipped without
  re-verification; archived videos are not re-checked for subtitle backfill.
- Non-goals: concurrency, cookies, changing single-video or playlist order
  and stdout contracts, parsing every possible channel tab (e.g. `/about`).
- Verification: offline contract tests, quality/chezmoi suites, then a live
  run for the two new uploads in `/mnt/usb-8tb/yt/xqc-vibe-coding` after
  seeding the archive with the 32 existing video IDs.

## Checklist

- [x] Capture repo state and inspect existing script, tests, docs, fixture.
- [ ] RED: add channel/limit/archive tests to `tests/test_yt_dl.py`.
- [ ] GREEN: implement channel URL parsing, `--latest`, archive mode.
- [ ] Update `docs/yt-dl.md`.
- [ ] Apply with `chezmoi apply ~/scripts/yt-dl`, verify byte-identical.
- [ ] Seed archive and run live channel download with `--srt`.
- [ ] Commit focused files (script, tests, docs, plan) and push.

## Risks / Rollback

- Title changes alone can no longer duplicate downloads in channel mode
  because the archive is keyed by video ID.
- Re-running a channel run will not backfill missing subtitles for
  archived IDs; direct video URL or playlist mode remains available.
- Rollback: revert the commit and reapply with chezmoi; delete
  `.yt-dl-archive` if desired.
