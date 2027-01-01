#!/usr/bin/env python3
"""Capture the images of X/Twitter posts into a docs directory.

Reads Discord messages, takes the tweets they unfurl and saves every image of
each tweet, grouped per tweet. Discord unfurls carry the original
pbs.twimg.com URLs, so this also works for posts that are deleted, protected or
NSFW-flagged and are therefore invisible to the public web.

A tweet with more images than one Discord message can show arrives as several
messages; they are merged by tweet id and ordered oldest message first, so a
19-image post gets 01.jpg .. 19.jpg in tweet order.

Output: <--out>/<tweet-id>-<author>/01.jpg, 02.jpg, ... plus post.txt (source,
author, post text, Discord message ids) and images.txt (the source URL of every
image, one per line).

Examples:
  scripts/capture-tweets.py --message 1588417384480252050 --out docs/tweets
  scripts/capture-tweets.py --after 1588417379497418762 --channel 1555750085101494272 --out docs/tweets
  scripts/capture-tweets.py --message 1588417384480252050 --dry-run
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

API = "https://discord.com/api/v10"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def die(message, code=1):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def token():
    value = os.environ.get("DISCORD_BOT_TOKEN")
    if value:
        return value
    path = os.path.expanduser("~/.config/jarvis/.env")
    if os.path.exists(path):
        for line in open(path):
            if line.startswith("DISCORD_BOT_TOKEN="):
                return line.split("=", 1)[1].strip()
    die("no DISCORD_BOT_TOKEN in the environment or ~/.config/jarvis/.env")


def api(path, bot, missing_is_empty=False):
    """GET a Discord endpoint, honouring rate limits. 404 returns None."""
    for _ in range(5):
        proc = subprocess.run(
            ["curl", "-s", "-m", "20", "-w", "\n%{http_code}", "-H", f"Authorization: Bot {bot}", f"{API}{path}"],
            capture_output=True, text=True,
        )
        body, _, status = proc.stdout.rpartition("\n")
        if status.strip() == "404" and missing_is_empty:
            return None
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            time.sleep(2)
            continue
        if isinstance(payload, dict) and payload.get("retry_after"):
            time.sleep(float(payload["retry_after"]))
            continue
        if status.strip() != "200":
            die(f"Discord returned {status.strip()} for {path}: {body[:120]}")
        return payload
    die(f"Discord request failed: {path}")


def text_channels(bot):
    """Every text channel the bot can see, as (channel id, guild name, channel name)."""
    out = []
    for guild in api("/users/@me/guilds", bot):
        for channel in api(f"/guilds/{guild['id']}/channels", bot):
            if channel.get("type") == 0:
                out.append((channel["id"], guild["name"], channel["name"]))
    return out


def find_channel(bot, message_id, hint, cache):
    if hint:
        return hint
    if not cache:
        cache.extend(text_channels(bot))
    for channel, guild, name in cache:
        body = api(f"/channels/{channel}/messages?around={message_id}&limit=1", bot, missing_is_empty=True)
        if body and body[0].get("id") == message_id:
            print(f"message {message_id} lives in #{name} ({guild})")
            return channel
    die(f"message {message_id} is not in any channel the bot can see")


def fetch_messages(args, bot):
    """Messages oldest first, from --message ids or a --after window in one channel."""
    if args.message:
        channel = find_channel(bot, args.message[0], args.channel, [])
        found = [api(f"/channels/{channel}/messages/{mid}", bot, missing_is_empty=True) for mid in args.message]
        missing = [mid for mid, body in zip(args.message, found) if not body]
        if missing:
            die(f"messages not found: {', '.join(missing)}")
        return sorted(found, key=lambda message: int(message["id"]))
    channel = args.channel or die("--channel is required with --after")
    out, after = [], args.after
    while True:
        page = api(f"/channels/{channel}/messages?after={after}&limit=100", bot)
        if not page:
            break
        out.extend(page)
        after = max((message["id"] for message in page), key=int)
        if len(page) < 100:
            break
    return sorted((message for message in out if int(message["id"]) >= int(args.after)), key=lambda message: int(message["id"]))


def posts(messages):
    """One entry per (tweet, image), ordered oldest message first, deduplicated."""
    seen, groups = {}, {}
    for message in messages:
        for index, embed in enumerate(message.get("embeds", [])):
            image = (embed.get("image") or {}).get("url")
            match = re.search(r"(?:x|twitter)\.com/([A-Za-z0-9_]+)/status/(\d+)", embed.get("url") or "")
            if not (image and match):
                continue
            tweet = match.group(2)
            key = re.sub(r"\?.*", "", image)
            if key in seen:
                groups[tweet]["messages"].add(message["id"])
                continue
            seen[key] = True
            group = groups.setdefault(tweet, {
                "tweet": tweet, "author": match.group(1), "images": [], "messages": set(),
                "author_name": "", "text": "",
            })
            group["images"].append((int(message["id"]), index, image, key))
            if (embed.get("author") or {}).get("name"):
                group["author_name"] = group["author_name"] or embed["author"]["name"]
            if (embed.get("description") or "").strip() and not group["text"]:
                group["text"] = embed["description"].strip()
            group["messages"].add(message["id"])
    return groups


def write_post(group, folder, out_dir):
    messages = ", ".join(str(mid) for mid in sorted(group["messages"], key=int))
    with open(os.path.join(folder, "post.txt"), "w") as handle:
        handle.write(
            f"source: https://x.com/{group['author']}/status/{group['tweet']}\n"
            f"author: {group['author_name'] or group['author']}\n"
            f"discord_messages: {messages}\n\n{group['text']}\n"
        )
    with open(os.path.join(folder, "images.txt"), "w") as handle:
        for _, _, image, _key in sorted(group["images"], key=lambda item: (item[0], item[1])):
            handle.write(f"{image}\n")


def save(group, out_dir, dry_run, replace):
    folder = os.path.join(out_dir, f"{group['tweet']}-{group['author']}")
    ordered = sorted(group["images"], key=lambda item: (item[0], item[1]))
    if dry_run:
        print(f"{folder}: {len(ordered)} images")
        for number, item in enumerate(ordered, 1):
            print(f"  would save {number:02d}.jpg <- {item[2]}")
        return
    if replace and os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(folder, exist_ok=True)
    for number, item in enumerate(ordered, 1):
        image = item[2]
        target = os.path.join(folder, f"{number:02d}.jpg")
        subprocess.run(["curl", "-s", "-A", UA, "-o", target, image], check=True)
        if not os.path.getsize(target):
            die(f"empty download: {image}")
    write_post(group, folder, out_dir)
    total = sum(os.path.getsize(os.path.join(folder, name)) for name in os.listdir(folder) if name.endswith(".jpg"))
    print(f"saved {folder}: {len(ordered)} images, {total} bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--message", nargs="+", default=[], metavar="ID", help="Discord message ids to unfurl")
    parser.add_argument("--after", metavar="ID", help="every message in --channel newer than this id")
    parser.add_argument("--out", default="docs/tweets", metavar="DIR", help="output directory (default: docs/tweets)")
    parser.add_argument("--channel", metavar="ID", help="Discord channel id")
    parser.add_argument("--replace", action="store_true", help="delete each tweet directory before writing")
    parser.add_argument("--dry-run", action="store_true", help="print what would be saved")
    args = parser.parse_args()
    if not args.message and not args.after:
        parser.print_help()
        die("give --message ids or --after with --channel")
    bot = token()
    groups = posts(fetch_messages(args, bot))
    if not groups:
        die("no tweet with images found in those messages")
    for group in groups.values():
        save(group, args.out, args.dry_run, args.replace)
    return 0


if __name__ == "__main__":
    sys.exit(main())
