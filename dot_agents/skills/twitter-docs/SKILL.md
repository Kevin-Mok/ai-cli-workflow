---
name: twitter-docs
description: Use for "capture tweet images", "tweet into docs" or "unfurl thread images". Resolve Discord message IDs through Discord unfurls to save X/Twitter originals from pbs.twimg.com with source links when public mirrors return 404 or no body for hidden posts.
---

# Twitter Docs

Save a post’s original images in a repository with their source URLs. Resolve the
Discord messages, preview the complete thread, then capture and check the files.

## Resolve the post

- A Discord message ID identifies a message. Read the X status URL in its embed
  to get the tweet ID. For a bare X link, locate the corresponding message in an
  authorized channel or ask for the message link if the channel is unknown.
- Public mirrors can return 404 or an empty body for deleted, protected or
  NSFW-flagged posts. Skip further mirror requests once that happens. Use only
  accessible unfurls. No X login or cookies are needed.
- The bundled `scripts/capture-tweets.py` reads `DISCORD_BOT_TOKEN` from the
  environment or `~/.config/jarvis/.env`. Keep credentials out of logs and docs.
  Prefer a channel ID. Without it, `--message` searches visible text channels
  for the first ID. All IDs in one invocation must share a channel.

## Preview and capture

Run from the destination repository. Use the installed script below, or the
equivalent path under this skill. Replace placeholders with Discord IDs.

```sh
python3 ~/.agents/skills/twitter-docs/scripts/capture-tweets.py --after <message-id> --channel <channel-id> --out docs/tweets --dry-run
python3 ~/.agents/skills/twitter-docs/scripts/capture-tweets.py --message <id> <id> --channel <channel-id> --out docs/tweets --dry-run
```

A single unfurl may show only four images. A 19-image thread can span five
messages. Use `--after` with the message **before** the first wanted embed, or
list every relevant message with `--message`. The script groups by tweet ID,
orders by message ID then embed position and deduplicates image URLs within
the run. Compare counts with the post text and check for original
`pbs.twimg.com` links with `?name=orig`. The script saves the supplied URL as is.

If no images appear, report that result and stop. Otherwise repeat the checked
command without `--dry-run`. For a recapture, use a fresh output directory and
compare before replacing files. Existing numbered images and provenance files
can be overwritten. **`--replace` deletes the entire tweet folder**, including
any `NOTES.md` or local edits.

## Verify the docs

Under `docs/tweets/<tweet-id>-<author>/`, open each numbered JPG in order.
Match each file to its line in `images.txt`. Check the X source URL, author,
post text and Discord message IDs in `post.txt`. Check publication scope before
sharing provenance. Use Git LFS for files over 3 MB where required.

When in scope, index each post in `docs/tweets/README.md` with the author link,
topic, image count and relevance. For instructional posts, write a sibling
`NOTES.md` with one section per image, matching citations such as `(01)` on
each bullet, a concrete project action and a final “Applying this here” section.
Separate post-only details from visible evidence. For multiple posts, assign
one worker per directory and have the lead review every panel before committing.
Stage only the requested paths.
