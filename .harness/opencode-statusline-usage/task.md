# Task: OpenCode Statusline Usage

This task extends the OpenCode statusline plugin so the footer shows 5-hour and weekly usage percentages for every provider that has a quota API, and swaps those segments automatically when the model or provider changes.

## Request

"do usage work in all models. i want it to dynamic change statusline when changing models in opencode."

## Constraints

- Extend `dot_config/opencode/plugins/statusline`; do not install a third-party usage plugin.
- The TUI stays credential-free: keys resolve on the server and only percentages cross RPC.
- Never print, log, or write a key value; `auth.json` is never read directly by the plugin.
- Keep unrelated uncommitted work untouched; nothing is committed or pushed without a separate ask.
- Apply live with a targeted `chezmoi apply` of the statusline files, not a full `refresh-config`.
- `src/quota.ts` stays free of OpenCode imports so the Python test can import it.

## Deliverables

- `src/quota.ts`: parsers for Z.ai and OpenCode Go usage, `quotaSource(providerID)`.
- `src/rpc.ts`: RPC contract carrying `providerID`.
- `src/index.ts`: server dispatch per provider.
- `src/tui.tsx`: segments that follow the current model's provider.
- `tests/test_opencode_statusline_quota.py`: parser regression tests.
- `plans/opencode-statusline-plugin.md` and the statusline entry in `docs/smoke-tests.md`, updated to match.
- `.harness/opencode-statusline-usage/{progress,checks}.md`.

## Observable Acceptance Criteria

1. With a `zai-coding-plan` model active, the footer shows `5h N% │ wk N%` from the Z.ai quota API.
2. With an `opencode-go` model active (default `opencode-go/deepseek-v4.1-flash`), the footer shows `5h N% │ wk N%` from `https://opencode.ai/zen/go/v1/usage`.
3. Switching model or provider inside one OpenCode session swaps the segments without a restart.
4. A provider with no quota source (`opencode` free tier, unknown) hides the segments and shows no error.
5. `python3 -m unittest tests.test_opencode_statusline_quota` passes.
6. `~/.local/share/opencode/log/opencode.log` shows `statusline/get http.status=200` and no `[statusline]` error lines after a restart.
7. No key value appears in the log, the repo diff, or chat.
