# Progress: OpenCode Statusline Usage

Updated: 2026-12-15

## Files

- `plans/opencode-statusline-plugin.md`: active plan; updated for per-provider usage.
- `.harness/opencode-statusline-usage/task.md`: acceptance criteria (DC1-DC7).
- `.harness/opencode-statusline-usage/checks.md`: evidence review.
- `prompts/gemini-opencode-statusline-usage-fix.md`: handoff prompt for Gemini.
- `dot_config/opencode/plugins/statusline/src/{quota,rpc,index,tui}.tsx|ts`: implementation.
- `tests/test_opencode_statusline_quota.py`: parser tests.

## Done / Checks Run

- `src/quota.ts`, `src/rpc.ts`, `src/index.ts`, `src/tui.tsx` rewritten: per-provider cache, Go + Z.ai fetchers, TUI provider switching.
- `python3 -m unittest tests.test_opencode_statusline_quota` → 7 tests, OK.
- `chezmoi apply --verbose ~/.config/opencode/plugins/statusline` → `diff -rq` repo `src/` vs live `src/` IDENTICAL.
- Z.ai endpoint verified live: `GET https://api.z.ai/api/monitor/usage/quota/limit` → 200 (raw key in `Authorization`).
- OpenCode Go endpoint verified live: `GET https://opencode.ai/zen/go/v1/usage` with `Authorization: Bearer` and `User-Agent: opencode/2.5.1` → 200 (`rolling` 0%, `weekly` 45%).
- Dead ends, do not retry: `/zen/v1/usage` and `/zen/v1/inference/go/usage` (404); `opencode serve --service` auth probe (401); grepping the 274 MB `~/.opencode/bin/opencode` for the slot disposal method (no match).
- Key-shaped-string scan of harness files, Gemini prompt, and added diff lines → no matches (DC7).

## Next Action

- User restarts OpenCode; verify `statusline/get http.status=200` and footer `5h 0% │ wk 45%` on `opencode-go/deepseek-v4.1-flash`; switch models and confirm swap.

- Slot cleanup in `src/tui.tsx` guarded (`remove` called only when it is a function); re-applied, `diff -rq` IDENTICAL, 7 tests OK.
- `plans/opencode-statusline-plugin.md` and the `docs/smoke-tests.md` statusline entry updated.

## Open

- Live footer proof (DC1-DC4, DC6) needs an OpenCode restart by the user; running TUI has not loaded new `tui.tsx`.
- `index.ts`/`rpc.ts`/`tui.tsx` cannot be type-checked locally (no `@opencode/plugin` types). Slot disposal API still unknown; guarded, not fixed.

Nothing committed or pushed.
