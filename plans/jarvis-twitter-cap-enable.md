# Jarvis twitter-cap: enable in the live channel and de-duplicate command names

## Goal

Enable the `twitter-cap` capability for guild `430798446723727367` /
channel `443954787038265344`, where the standalone `twitter-cap-bot` already
enforces caps. Rename the Jarvis cap commands so they do not duplicate that
bot's `cap_*` slash names, and pick names a moderator can guess.

## Decision

Standalone bot owns `cap_channel`, `cap_reader`, `cap_source`, `cap_user`,
`cap_default`, `cap_clear`, `cap_status`, `cap_reset`, `cap_help`. Jarvis uses
the `tweet_` family instead, keeping one command per action so per-command
Discord permissions stay intact (a `/twitter-cap` subcommand group would force
one permission level on all subcommands):

| Old | New | Purpose |
| --- | --- | --- |
| `cap_channel` | `tweet_channel` | set this server's monitored channel (Manage Server) |
| `cap_reader` | `tweet_reader` | summary jump follows these reactions |
| `cap_source` | `tweet_source` | summary jump targets this poster |
| `cap_user` | `tweet_member_limit` | personal daily cap for one member |
| `cap_default` | `tweet_default_limit` | default daily cap for the channel |
| `cap_clear` | `tweet_exempt` | exempt a member from all caps |
| `cap_status` | `tweet_status` | allowance and live counters |
| `cap_reset` | `tweet_reset` | reset counters, confirmation required |
| `cap_help` | `tweet_help` | usage summary |

Internal reset button ids (`capreset:`) are not slash commands and stay.

## Steps

- [x] Rewrite command names in `cap.ts`, `commands.json`, `bridge.ts`
      capability mapping, tests, and docs.
- [x] Rename in the help text and every operator-facing string.
- [x] Run `bun test` and strict `tsc`.
- [x] Enable `twitter-cap` in live `~/.config/jarvis/access.json` for channel
      `443954787038265344` (backed up first, not committed).
- [x] Migrate legacy `twitter-cap-bot/guild_data/430798446723727367` into
      `~/.local/state/jarvis/twitter-cap` (read-only on the source).
- [x] Provide reply-pair ids to the bridge through a machine-local systemd
      drop-in, not through the repo.
- [x] Restart `jarvis-bridge.service`, confirm command sync and tracking.
- [x] Write `docs/user/twitter-cap-testing.md`.
- [x] Fix live recovery: use discord.js `messages.fetch` pagination and correct
      `utcForLocal` day-boundary math; add regression tests.

## Verification

- `bun test` 262 pass, 1 skip, 0 fail (1367 expects); `cap.test.ts` 17 pass.
- Strict tsc clean for cap modules.
- Live guild `430798446723727367` synced 33 commands, including 9 `tweet_*`.
- Recovery logged `cap: recovered today's surviving messages ...`; DB shows the
  migrated counters and a live `📊 Daily tweet summary` dashboard at cap 50.
- Standalone `twitter-cap-bot.service` stopped and disabled.

## Incidents

- [2026-12-20 cap recovery failure](../docs/postmortem/2026-12-20-jarvis-cap-recovery-history.md).

## Risks

- Renaming commands unregisters the old guild commands at next sync; nothing
  else calls them.
- Live `access.json` edits are machine-local and must not be committed.
- The standalone bot is stopped and disabled; rollback is re-enabling it after
  removing `twitter-cap` from the live policy, because both bots must not
  enforce the same cap at once.
