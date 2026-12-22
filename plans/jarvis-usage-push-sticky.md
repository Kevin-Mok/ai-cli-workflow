# Jarvis Usage Push Through Jarvis: Sticky Messages + Push Rate

**Goal:** `claude-usage-notify` pushes stay owned by Jarvis (bot token, Jarvis
config dir), but each provider becomes one sticky Discord message: Jarvis
captures the returned message ID, edits that same message on later pushes
instead of reposting, and the provider header carries ai-pace's push rate
(`📊 **Codex usage** · baseline · push 10x`).

## Context

- `dot_local/bin/executable_claude-usage-notify` already posts with
  `DISCORD_BOT_TOKEN` from `~/.config/jarvis/.env` to
  `~/.config/jarvis/claude-usage-notify.json`'s `channelId`, so the message
  already renders as the Jarvis app. Nothing routes through `jarvis post`
  webhooks.
- `post_discord()` discards the Discord response, so no message ID is known.
- `render_use_now()` already reads `ai-pace --once --json`; per-lane pace text
  comes from `lane_burn()` + `lane_pace_text()` (`push 10x`,
  `on pace 0.9x · hold`, `2.5x fast · ease off`).
- State: `~/.local/state/jarvis/claude-usage-notify.json`,
  `{"providers": {"<name>": {"windows": {...}}}}`.

## Decisions

- Sticky key lives in provider state: `discord: {message_id, channel_id}`.
- Single-chunk messages only: a >2000-char block posts fresh chunks and clears
  the sticky ID (no duplicate chunk leftovers).
- Edit path: `PATCH /channels/<cid>/messages/<mid>`; a 404 falls back to a
  fresh POST and stores the new ID. Other HTTP errors raise.
- Channel change reposts (stored channel must equal the target channel).
- Push rate in header, only when the ai-pace lane exists:
  `📊 **<Provider> usage** · <status> · <pace>`; missing ai-pace keeps the
  current header and omits `Use now`.
- Non-goals: no changes to the `jarvis post` webhook path, no changing the
  notifier timer cadence, no per-provider `Use now` lines.

## Steps

- [ ] 1. RED: add tests for sticky edit, 404 fallback, state persistence
  across two runs, pace-in-header, and multi-chunk no-sticky.
- [ ] 2. `post_discord()` gains sticky edit-or-create, returns message IDs,
  parses response bodies, disables mentions on both paths.
- [ ] 3. `compose_message(..., pace=None)` appends ` · <pace>` to the header.
- [ ] 4. `main()`: carry `(provider, text, sticky)` per message, lazily fetch
  ai-pace once, compute per-provider pace, store/clear `discord` state, keep
  old sticky on skipped messages.
- [ ] 5. Docs: `docs/jarvis.md`, `docs/jarvis-smoke-tests.md` (row 2b),
  `docs/smoke-tests.md` notifier check.
- [ ] 6. Verify: Python suite, dry-run fixtures, `jarvis test claude`,
  `jarvis test opencode`, `refresh-config`, live sticky edit probe.

## Risks

- Discord edit does not notify; sticky usage becomes a single updating
  message. Rollback: remove `discord` keys from state and restore the prior
  `post_discord` body from `git show HEAD~1`.
- A deleted message must not block pushes: covered by the 404 fallback.
- Provider removal leaves the old sticky message in the channel; documented,
  manual cleanup.
- Dirty tree has unrelated `~/.config/opencode`/skill work: stage only
  touched files.

## Verification

- `python3 -B -m unittest tests.test_claude_usage_notify -v`
- `claude-usage-notify --dry-run --state-file /tmp/opencode/usn.json`
- `jarvis test claude`, `jarvis test opencode`
- `refresh-config`, then one live timer run and a follow-up run to observe
  the same message ID being edited.

## Progress

- [x] Recording initial state.
- [x] 1. RED tests added: sticky edit, 404 repost, multi-chunk no-sticky,
  pace in header, `provider_pace`, two-run live edit. Observed 6 errors
  (`unexpected keyword argument 'pace'/'message_id'`,
  `no attribute 'provider_pace'`).
- [x] 2. `post_discord()` edits a single-chunk sticky (`PATCH`), captures
  Discord's returned `id`, falls back to `POST` on 404, returns ids.
- [x] 3. `compose_message(..., pace=None)` appends ` · <pace>` to the header.
- [x] 4. `main()` carries `{provider,text,sticky}`, fetches ai-pace lazily,
  writes/clears `providers.<name>.discord` (`channel_id`, `message_id`).
- [x] 5. Docs: `docs/jarvis.md` (sticky + pace), `docs/jarvis-smoke-tests.md`
  rows 2b/2c, `dot_local/share/jarvis/contract.md` state row.
- [x] 6. Verify + apply.

## Verification

- `python3 -B -m unittest tests.test_claude_usage_notify` → `Ran 23 tests ... OK`.
- Scoped live apply (`chezmoi apply ~/.local/bin/claude-usage-notify`) after
  `refresh-config` stopped on unrelated `.config/opencode` local drift; `diff`
  to the chezmoi source is empty.
- Live dry run (~/.local/bin copy): headers carry ` · push 1.7x` / ` · push`
  / ` · 1.8x fast · ease off`, omitted for Cursor (no lane).
- Live probe 1 (temp channel, deleted after): 6 baselines posted, 6 message ids
  captured, `PATCH` on a captured id changed content with message count
  unchanged → PASS.
- Live probe 2 (temp channel, deleted after): first run posted 5 baselines, rewound
  stored buckets, second run edited all 5 in place, count unchanged, crossing
  rows present → PASS.
- `jarvis test claude` → PASS (2 turns, edit allowed, sudo denied).
- `jarvis test opencode` → PASS (2 turns, edit allowed, sudo denied).

## Review Notes

- Live migration done 2026-12-21 21:0x: one truthful baseline push per
  provider into `#claude-usage-notify` (Codex `push 14x`
  `1584752869217931307`, Cursor `1584752870299799556`, Z.ai `push 2.5x`
  `1584752872208343061`, agy `1.8x fast · ease off`
  `1584752873416302674`, OpenCode Go `2.7x fast · ease off`
  `1584752876071424001`); captured IDs copied into the live state so the timer
  edits those messages from now on. Live state backed up as
  `claude-usage-notify.json.bak-20261221-sticky`.
- Claude posted nothing that run (quota stale), so it has no sticky record yet;
  its next change posts fresh and then sticks.
- Older pre-sticky usage messages remain above in the channel; delete once.
