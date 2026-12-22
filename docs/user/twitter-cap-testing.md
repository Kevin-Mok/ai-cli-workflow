# Twitter Cap Testing

## Workflow Usage

Enable the capability for one channel, migrate the Python bot's data, and restart the bridge:

```bash
# 1. Add "twitter-cap" to the channel's capabilities in ~/.config/jarvis/access.json
#    (channel 443954787038265344 already does).
cd ~/linux-config/dot_local/share/jarvis
bun cap-migrate.ts --from ~/coding/twitter-cap-bot
systemctl --user stop --now twitter-cap-bot.service
systemctl --user restart jarvis-bridge.service
```

Then in Discord:

1. `/tweet_channel channel:#twitter` sets the monitored channel.
2. `/tweet_status` shows the count, cap, and remaining allowance.
3. `/tweet_help` lists the whole `tweet_*` family.
4. `/tweet_default_limit limit:50`, `/tweet_member_limit`, `/tweet_exempt`, and
   `/tweet_reset` are moderator commands behind Manage Messages.

## Smoke Test

```bash
cd ~/linux-config/dot_local/share/jarvis && bun test cap.test.ts
```

## Expected Output

```text
20 pass
0 fail
```

Exit status 0. Live proof after a bridge restart:

```bash
journalctl --user -u jarvis-bridge.service --since "-2m" --no-pager -o cat | grep "cap:"
```

Shows `cap: recovered today's surviving messages in channel 443954787038265344; saved sent counts preserved`,
and the channel keeps a `📊 Daily tweet summary` dashboard with the current cap.

To check sticky placement, post a tweet link in the monitored channel:

1. The summary appears below the new message within the next second.
2. Its count updates to include the new message without the old copy reappearing.
3. After Jarvis posts its unfurl preview reply below the link, the summary
   reposts once more and ends below that reply as the channel's newest message.

Bursts of links must not queue one full delete-plus-send per link; the summary
moves once per drain pass and then edits.

## Open In Viewer

In Neovim: `nvim docs/user/twitter-cap-testing.md`, then press `<F8>` to toggle
the `github-preview.nvim` Chrome preview window. Press `<F9>` to stop and
restart the preview if needed.
