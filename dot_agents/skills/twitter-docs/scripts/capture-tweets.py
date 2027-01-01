#!/usr/bin/env python3
"""Capture the images of X/Twitter posts into a docs directory.

Read Discord messages by id, take the tweet each one unfurls, and save every
image of that tweet. Discord unfurls carry the original pbs.twimg.com URLs, so
this also works for posts that are deleted, protected or NSFW-flagged and
therefore invisible to the public web.

Output: <--out>/<tweet-id>-<author>/01.jpg, 02.jpg, ... and a post.txt holding
the source URL, the author, the post text and the Discord message id.

Examples:
  scripts/capture-tweets.py --message 1588417384480252050 --out docs/tweets
  scripts/capture-tweets.py --message 1588417384480252050 1588417522611257459 --dry-run
"""

import argparse
import json
import os
import re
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


def embeds_of(message, message_id):
    out = []
    for embed in message.get("embeds", []):
        image = (embed.get("image") or {}).get("url")
        match = re.search(r"(?:x|twitter)\.com/([A-Za-z0-9_]+)/status/(\d+)", embed.get("url") or "")
        if not (image and match):
            continue
        out.append({
            "tweet": match.group(2),
            "author": match.group(1),
            "author_name": (embed.get("author") or {}).get("name", ""),
            "image": image,
            "text": embed.get("description") or "",
            "message": message_id,
        })
    return out


def save(entry, out_dir, dry_run, planned):
    folder = os.path.join(out_dir, f"{entry['tweet']}-{entry['author']}")
    number = planned.get(folder, 1)
    while os.path.exists(os.path.join(folder, f"{number:02d}.jpg")):
        number += 1
    planned[folder] = number + 1
    target = os.path.join(folder, f"{number:02d}.jpg")
    if dry_run:
        print(f"would save {target} <- {entry['image']}")
        return
    os.makedirs(folder, exist_ok=True)
    subprocess.run(["curl", "-s", "-A", UA, "-o", target, entry["image"]], check=True)
    size = os.path.getsize(target) if os.path.exists(target) else 0
    if not size:
        die(f"empty download: {entry['image']}")
    if number == 1:
        with open(os.path.join(folder, "post.txt"), "w") as handle:
            handle.write(
                f"source: https://x.com/{entry['author']}/status/{entry['tweet']}\n"
                f"author: {entry['author_name'] or entry['author']}\n"
                f"discord_message: {entry['message']}\n\n{entry['text']}\n"
            )
    print(f"saved {target} ({size} bytes)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--message", nargs="+", required=True, metavar="ID", help="Discord message ids to unfurl")
    parser.add_argument("--out", default="docs/tweets", metavar="DIR", help="output directory (default: docs/tweets)")
    parser.add_argument("--channel", metavar="ID", help="Discord channel id, skips the channel scan")
    parser.add_argument("--dry-run", action="store_true", help="print what would be saved")
    args = parser.parse_args()
    bot = token()
    cache = []
    planned = {}
    for message_id in args.message:
        channel = find_channel(bot, message_id, args.channel, cache)
        message = api(f"/channels/{channel}/messages/{message_id}", bot)
        found = embeds_of(message, message_id)
        if not found:
            die(f"message {message_id} unfurls no tweet with images")
        for entry in found:
            save(entry, args.out, args.dry_run, planned)
    return 0


if __name__ == "__main__":
    sys.exit(main())
