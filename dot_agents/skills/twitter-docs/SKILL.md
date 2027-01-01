---
name: twitter-docs
description: Use when capturing the images of X/Twitter posts into a repository docs directory ("save this tweet to docs", "pull the images from this thread", "capture tweet 1588417384480252050"), especially posts that the public web hides. Reads Discord message ids through Discord unfurls because deleted, protected and NSFW-flagged posts return no body from the public APIs.
---

# Twitter Docs

Copy the originals of an X/Twitter post into `docs/` and keep a provenance file
beside them. The reliable route is a Discord message that unfurls the post.

## Why Discord unfurls

`api.fxtwitter.com`, `cdn.syndication.twimg.com` and the logged-out GraphQL
endpoint all answer 404 or an empty body for posts that are deleted, protected
or NSFW-flagged. The tweet ids look valid and the author exists; only a
logged-in viewer sees the post.

A Discord client that unfurls that post still holds the `pbs.twimg.com` image
URLs in the message embeds, and those URLs are public CDN objects. So:
Discord message id -> embeds -> original image. No X session, cookie file or
account access needed.

The discord-message-id mistake is easy to make: a user pasting ids from Discord
means Discord ids, not tweet ids. Resolve them through the message before
concluding a post is dead.

## Capture

`scripts/capture-tweets.py` does the whole job. Bot token comes from
`DISCORD_BOT_TOKEN` or `~/.config/jarvis/.env`.

```sh
scripts/capture-tweets.py --message 1588417384480252050 --out docs/tweets
scripts/capture-tweets.py --message 1588417384480252050 1588417522611257459 --dry-run
scripts/capture-tweets.py --message <id> --channel <channel-id> --out docs/tweets
```

`--channel` skips the scan of every visible channel that otherwise locates the
message. Keep `--dry-run` for a check before writing.

Output per post, one directory per tweet id:

```
docs/tweets/<tweet-id>-<author>/01.jpg 02.jpg 03.jpg 04.jpg
docs/tweets/<tweet-id>-<author>/post.txt
```

`post.txt` holds the source URL, the author, the post text and the Discord
message id. Re-running appends after the existing files and leaves `post.txt`
alone.

## Docs index and notes

Add one row per post to `docs/tweets/README.md` (directory, what the post
teaches, author link, image count) and a short "why it is here" line tying the
post to the repository's subject.

A post of instructional panels earns a `NOTES.md` beside the images: one
section per image citing `(01)`, `(02)` ..., then a "Applying this here" block.
Every claim must be visible in the cited image, and every section ends with one
concrete action for this repository. Hand that work to a worker when there are
several posts; the orchestrator reviews the notes against the images and owns
the commit.

## Rules

- Original images only: keep `?name=orig`, never the resized Discord proxy.
- Cite the Discord message id in `post.txt`; it is the only surviving proof when
  the post disappears.
- Stage only the captured directories and the notes; a repository may hold
  unrelated untracked work.
- Never retry the public mirrors for a post that answered empty once; the
  Discord route is what works.
- Images run 300-800 KB each in practice; anything over 3 MB needs Git LFS.
