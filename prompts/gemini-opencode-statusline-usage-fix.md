## Goal and Done Criteria

Goal: make the OpenCode statusline plugin show `5h N% │ wk N%` for every provider with a quota API and swap those segments when the model changes.

- DC1: `zai-coding-plan` model active → segments from the Z.ai quota API.
- DC2: `opencode-go/deepseek-v4.1-flash` active → segments from the OpenCode Go usage API.
- DC3: switching model in one session swaps segments, no restart.
- DC4: provider without a quota source (`opencode`, unknown) hides segments, no error.
- DC5: `python3 -m unittest tests.test_opencode_statusline_quota` passes.

## Constraints

- Repo: `/home/kevin/linux-config`. Edit only `dot_config/opencode/plugins/statusline/src/{index.ts,tui.tsx}` plus tests and docs.
- TUI stays credential-free; keys resolve on the server, only percentages cross RPC.
- Never print or log a key value. Do not read `auth.json` directly; use `context.client.integration`.
- No `@opencode/plugin` types locally: `index.ts` and `tui.tsx` cannot be type-checked. Only a running OpenCode and its log prove them.
- Do not commit or push. Do not touch other uncommitted files.

## Decisions

- `quotaSource(providerID)` in `src/quota.ts` returns `"zai"`, `"go"`, or `null`. Done.
- `src/rpc.ts`: `get` input `{ providerID, maxAgeMs? }`, snapshot has `providerID`, event `refreshed`. Done.
- Z.ai key: integration `zai-coding-plan`, env fallback `ZHIPU_API_KEY` / `ZAI_API_KEY`.
- Go key: integration `opencode`, stored `access` string, no env fallback.
- Quota segment red at 80%, else `theme.text.muted`.

## Current State

- `src/quota.ts`, `src/rpc.ts`, tests: done, 7 tests green.
- `src/index.ts`: still Z.ai-only. Single `cache`/`inflight`, `resolveKey` accepts only `type === "key"`, `get` ignores `providerID`.
- `src/tui.tsx`: `pull` calls `quota.get({ maxAgeMs })`, `refreshed` subscription accepts any event, `fiveHourLabel` imported but unused.

## Evidence and Failed Attempts

- DC5 — met — `python3 -m unittest tests.test_opencode_statusline_quota` → `Ran 7 tests`, OK.
- DC1 — open — Z.ai-only build passed before the `providerID` change — re-check after restart.
- DC2 — open — server dispatch missing — do step 1.
- DC3 — open — TUI change missing — do step 2.
- Failure: OpenCode usage endpoint 404 — Attempts: 2 — Last evidence: `/zen/v1/usage` and `/zen/v1/inference/go/usage` return 404 — Changed since: none — Retry when: never; use `/zen/go/v1/usage`.
- Failure: `opencode serve --service` 401 — Attempts: 3 — Changed since: none — Retry when: never.

## Artifacts

- [index.ts](../dot_config/opencode/plugins/statusline/src/index.ts): server to rewrite.
- [tui.tsx](../dot_config/opencode/plugins/statusline/src/tui.tsx): renderer to rewrite.
- [quota.ts](../dot_config/opencode/plugins/statusline/src/quota.ts): `parseQuota`, `parseGoUsage`, `quotaSource`.
- [rpc.ts](../dot_config/opencode/plugins/statusline/src/rpc.ts): RPC contract.

## Blockers

- None — no build blocker; live proof needs a manual OpenCode restart.

## Ordered Next Actions

1. Owner: implementer — Action: edit `src/index.ts` — Expected: per-provider `cache`/`inflight`; `fetchZai` (`Authorization: <key>`, `Accept-Language: en-US,en`, `https://api.z.ai/api/monitor/usage/quota/limit`); `fetchGo` (`Authorization: Bearer <key>`, `User-Agent: opencode/2.5.1`, `Accept: application/json`, `https://opencode.ai/zen/go/v1/usage`, `parseGoUsage`); `get` returns `no_credentials` when `quotaSource(providerID)` is null; `refreshIfStale` and the drift timer iterate cached providers; missing credentials at initial prime log nothing — Stop if: the integration API shape differs from `credential.type` / `credential.key` / `credential.access`.
2. Owner: implementer — Action: edit `src/tui.tsx` — Expected: `providerID` read from `context.ui.model.current()` in a memo; provider change calls `pull` with `{ providerID, maxAgeMs: 60_000 }` and replaces the snapshot; `refreshed` events with another `providerID` are ignored; unused import removed — Stop if: `context.ui.model.current()` has no `providerID`.
3. Owner: user — Action: `chezmoi apply ~/.config/opencode/plugins/statusline`, then restart OpenCode — Expected: footer shows `5h 0% │ wk 45%` on the default model.
4. Owner: implementer — Action: `grep -n "statusline" ~/.local/share/opencode/log/opencode.log | tail -12` — Expected: `statusline/get http.status=200`, no `[statusline]` error lines — Stop if: an error line appears; paste it back with the key redacted.
5. Owner: implementer — Action: switch to a `zai-coding-plan` model, then `opencode/deepseek-v4.1-flash-free` — Expected: segments swap, then hide.
