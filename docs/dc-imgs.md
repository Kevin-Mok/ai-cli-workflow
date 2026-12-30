# dc-imgs

Download image attachments from Discord by message id or channel id, using the
Jarvis bot token the bridge already stores.

## Usage

```bash
dc-imgs --msg 1587942090677952654 -d ./assets
dc-imgs --channel 1582831690252812300 --limit 50 -d /tmp/opencode/pics
dc-imgs --msg 1587942090677952654 --channel 1582831690252812300 -d .
dc-imgs --channel 1582831690252812300 --dry-run --plain
```

- `--msg ID`: fetch that one message. Without `--channel`, the bot scans every
  guild channel, active thread and DM it can see to find it.
- `--channel ID`: newest `--limit` messages (default 20, max 1000, paged).
- Token: `DISCORD_BOT_TOKEN`, else the `DISCORD_BOT_TOKEN=` line in
  `--env-file` (default `~/.config/jarvis/.env`).
- Only image attachments (png, jpg, gif, webp, bmp, avif, heic or an image
  content type) are saved. Existing files are skipped unless `--overwrite`.
  Duplicate filenames in one run gain the message id.
- `--json` prints one object with `source`, `dest`, `count` and `files`;
  `--plain` keeps output glyph-free; `--dry-run` lists without downloading.

Exit codes: `0` ok, `2` usage or missing token, `3` runtime or Discord API
failure, `130` interrupt.

## Notes

- Attachment CDN links need a normal browser `User-Agent`; the script sends one.
- The script lives in `scripts/executable_dc-imgs`, installs as `dc-imgs` through
  `sync-paths`, and is covered by `tests/test_dc_imgs.py` against a fake local
  API (`DC_IMGS_API` overrides the API base).
