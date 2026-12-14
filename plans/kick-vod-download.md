# Kick VOD downloader

Add `kick-vod`: list a Kick channel's recent VODs and download any of them
with audio at yt-dlp's best available quality, always without a resolution
cap. First target is xQc's Roblox vibe-coding series start (2026-12-08,
`01a25772-e408-7433-a9a7-4fc7a1417baa`).

## Scope and decisions

- Wrap yt-dlp like `scripts/executable_yt-dl`: no new dependencies beyond a
  current yt-dlp, ffmpeg, ffprobe. VOD pages resolve at
  `https://kick.com/<channel>/videos/<uuid>` (the `/video/<uuid>` shape 404s;
  `api/v1/video/<uuid>` is gone). The channel listing is the videos page via
  `--flat-playlist`, newest first, capped at the 50 most recent VODs.
- Always the highest quality: `bv*+ba/b` with `--format-sort res,fps
  --format-sort-force`, mirroring the recorded 2026-12-12 user preference
  (feedback.log). No resolution-cap flag. The target VOD tops out at 1080p60
  avc1+mp4a, so the merge target is MP4.
- Kick extractor warnings (browser impersonation, HLS subtitle tracks) are
  benign and constant, so extraction warnings do not fail the run (unlike
  yt-dl); raw yt-dlp diagnostics appear only on failure or with `--details`.
- Kick provides no subtitles for these VODs (verified 2026-12-12:
  `--list-subs` reports none and metadata `subtitles`/`automatic_captions`
  are empty; the manifest "subtitle" tracks are IVS timed metadata that
  yt-dlp already ignores). No subtitle flag is added. Local/API
  transcription is a possible follow-up, out of scope here.
- Selectors: `--list`, `--index N...` (1-based, newest first), `--date
  YYYY-MM-DD...` (local VOD start date, all matches that day),
  `--title-match TEXT` (case-insensitive, exactly one match required),
  `--url` (direct VOD page). `--sample SECONDS` fetches only the opening
  section at full quality for cheap verification and previews.
- Filenames: `<local-date>_<title-slug>_<uuid8>.mp4` plus a `-sample<N>s`
  suffix when sampling. Existing files are never overwritten.
- Default output `/mnt/linux-files-3/kick-vods`, sibling of yt-dl's default.
- Initial Git state is heavily dirty with unrelated tracked edits and many
  untracked files; this task only adds new files and appends docs sections,
  and stages/commits nothing without explicit approval.

## Assumptions (grounded in this session's probes)

- xqc VOD `01a25772-...` exists at 1080p60/720p60/480p/360p/160p HLS
  (yt-dlp `-F`, 2026-12-12); ids/timestamps/durations/views confirmed via
  the flat listing (37841s = 10:30:41 matches the requested VOD).
- A 120s 360p section download of the target VOD succeeded
  (`--download-sections` with `--concurrent-fragments 5`), producing
  `/tmp/opencode/kick-sample-360p.mp4` (10,335,916 bytes, 120.02s, h264+aac).

## Checklist

- [x] Record the highest-quality preference in feedback.log.
- [x] Write offline contract tests (fake yt-dlp/ffprobe) and observe RED.
- [x] Implement `scripts/executable_kick-vod`; offline suite GREEN.
- [x] Add `tests/check_kick_vod_live.py`; run it against the real channel.
- [x] Apply the script target via scoped chezmoi (full `refresh-config` is
      withheld: ~140 unrelated dirty managed files would deploy); verify
      installed `~/scripts/kick-vod` with --list, a 60 s best-quality sample,
      and repeat-run preservation.
- [x] Document: `docs/kick-vod.md`, README bullet, smoke-tests entries.

## Verification and rollback

Offline: `python3 -m unittest discover -s tests -p 'test_kick_vod.py' -v`
(no network or real yt-dlp needed). Live: `python3 tests/check_kick_vod_live.py`
(downloads a 60s best-quality sample of xqc's newest VOD into
`/tmp/kick-vod-live-*`, checks streams, duration, highest reported
resolution, and a full decode). Installed-path check after `rf` per
`tasks/lessons.md` 2026-09-19. Rollback: remove the new script/tests/docs
and run `rf`.

## Observed results

- 2026-12-12: research probes complete (VOD URL shape, formats, flat-listing
  fields, sample section download, local whisper engine, systemd slice caps).
  Correction: an earlier draft of this section claimed a RED run that had not
  happened — the offline suite had not been written yet.
- 2026-12-14: RED observed — first run errored for the wrong reason (a test
  import typo, fixed), then all 35 tests failed with
  `scripts/kick-vod is not implemented`, the intended missing-feature reason.
- 2026-12-14: GREEN — `python3 -m unittest discover -s tests -p
  'test_kick_vod.py'`: 35/35 OK. Neighbor regression `test_yt_dl.py`: 35/35 OK.
- 2026-12-14: second RED→GREEN cycle — the live run showed benign yt-dlp
  warnings leaking through the streaming download phase; the fake's required
  flag list gained `--no-warnings` (18 RED failures), the script gained the
  flag, and the suite returned to 35/35.
- 2026-12-14: installed `~/scripts/kick-vod` via scoped `chezmoi apply`
  (byte-identical, `cmp`); `--help` renders; `kick-vod xqc --list` shows the
  four vibe-coding VODs, Dec 8 `🩳CLICK` at row 5 (10:30:41, 111.3K views).
- 2026-12-14: live pipeline on the target — `kick-vod xqc --date 2026-12-08
  --sample 60 --srt --srt-model base.en -o /tmp/opencode/kick-vod-live`:
  58.76 MiB in 2 s at 25.48 MiB/s, VERIFIED 1920x1080 at 59.9997 fps, unit
  kick-srt-01a25772 queued, real SRT landed beside the sample (60.049667 s
  media, transcript content is real speech), temp dir removed. Slice caps
  confirmed live: `CPUQuotaPerSecUSec=3s`, `MemoryMax=16827465728`
  (25% of 12 cores / 62 GiB).
- 2026-12-14: repeat run preserved existing media, re-verified, printed the
  subtitle-file-exists notice, and leaked no warnings.
- 2026-12-14: `python3 tests/check_kick_vod_live.py` PASS — 60.94 MB
  1920x1080 60/1 sample of the newest VOD, streams and full decode clean.
  One prior failure was real: the repo source lacked the execute bit; fixed
  with `chmod +x` so checkout execution works like yt-dl's.

## Review notes

- Full `refresh-config` is withheld on purpose: the working tree carries
  ~140 unrelated dirty managed files, and a full apply would deploy them. The
  script target was applied and verified scoped; a later full `rf` re-applies
  it unchanged.
- README.md and docs/smoke-tests.md carry unrelated in-flight edits from
  another task; only the kick-vod hunks are staged for the commit via
  selective `git apply --cached`, preserving that work untouched.
- Emoji-only separators vanish from Kick titles, so slugs become long
  unbroken words; capped at 60 characters by design.
- The transcription job resolves `whisper` to an absolute PATH at queue time
  because systemd user units do not inherit the interactive PATH.
- Remaining limits: the `small.en` default model (roughly 466 MB first-use
  download into ~/.cache/whisper) was not fetched during verification;
  `base.en` proved the identical pipeline live. The live check exercises the
  repo script, matching `check_yt_dl_live.py`'s contract.
- Rollback: remove scripts/executable_kick-vod, tests/test_kick_vod.py,
  tests/check_kick_vod_live.py, docs/kick-vod.md, the README/smoke-test
  hunks, and this plan, then run `rf`; reboot or
  `systemctl --user reset-property --runtime kick-srt.slice CPUQuota
  MemoryMax` clears the runtime slice caps.
