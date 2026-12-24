# srt-backfill: fill missing English subtitles in a yt-dl directory

## Scope

Reusable replacement for the one-off backfill run on
`/mnt/usb-8tb/yt/xqc-vibe-coding` (2026-12-22): two `.mkv` files had no
`.en.srt`, `yt-dl --srt <video-url>` hit YouTube HTTP 429 on the subtitle
endpoint, and a direct `yt-dlp` call with browser cookies succeeded.

Deliverable: `scripts/executable_srt-backfill` (installs as `srt-backfill`),
tests, and a docs section. No change to `yt-dl` behaviour.

## Behaviour

1. Scan `DIR/*.mkv`; a video needs a subtitle when `<stem>.en.srt` is absent or
   empty.
2. Map stems to video IDs from `--source <channel-or-playlist-url>` using the
   same title-to-slug rule as `yt-dl` (`download_stem`), plus repeatable
   `--id STEM=VIDEOID` overrides.
3. Fetch English subtitles only (`--skip-download --write-subs
   --write-auto-subs --sub-langs en --convert-subs srt`), writing
   `<stem>.en.srt` beside the media.
4. Retry HTTP 429 with a growing delay (`--retries`, `--retry-delay`); report
   other yt-dlp failures once.
5. Never download or re-verify media.

## Contract

- Exit `0` all missing subtitles saved or none missing, `2` usage/invalid input,
  `3` unresolved stems or fetch failures, `130` interrupt.
- `--dry-run` lists planned work without yt-dlp calls.
- `--json` prints one machine-readable object to stdout; `--plain` drops emoji.
- `--cookies-from-browser` is passed through (429/bot-check recovery).
- Dependency check for `yt-dlp`; `--js-runtimes node` added when node exists.

## Checks

- [x] `srt-backfill --help` exit 0, usage line says `srt-backfill`.
- [x] unknown flag exit 2 naming the flag; missing directory exit 2 naming path.
- [x] dry run makes no yt-dlp call and lists every missing stem.
- [x] existing `.en.srt` untouched; only missing stems fetched.
- [x] 429 then success is retried, reported saved once.
- [x] unmatched stem exits 3 and names the stem.
- [x] `--plain` output has no emoji; `--json` output parses.
- [x] `python3 -m unittest tests.test_srt_backfill -v` passes (16 tests).
- [x] `srt-backfill` real run on `/mnt/usb-8tb/yt/xqc-vibe-coding` reported
      `50 already had English SRT, 0 saved, 0 failed, 0 unresolved`; a real
      network run in `/tmp/srt-backfill-real` matched title to `p-Ip7giwtv8`
      and saved a valid `.en.srt`.
- [x] scoped `chezmoi apply /home/kevin/scripts/srt-backfill` installed
      `~/scripts/srt-backfill` (full `refresh-config` was blocked by unrelated
      `.agents/skills/gh-fix-ci` local drift).

## Risks

- Channel titles can change, breaking title-to-stem matching; `--id` override
  and the ambiguous-stem report are the escape hatch.
- yt-dlp subtitle fetching can stay 429-limited or demand cookies; the script
  reports the failure instead of writing an empty file.
