# Decide: OpenCode Go vs Go Plus now free Flash has pool limits

Paste this handoff to Gemini. Research only, no repo edits. Use current web prices, not memory.

## Goal and Done Criteria

Goal: Decide whether Go Plus (US$40/mo) is needed for the DeepSeek V4.1 Flash 1214 daily driver now the free pool is demonstrably limited.
- DC1: Direct answer: Go Plus, stay on Go, or another flat-rate option, with all-in C$/month.
- DC2: Model paid Go usage under free-first routing using observed free-pool limits.
- DC3: Verify Go/Go Plus prices, pools, ceilings, request caps, pool sharing, and metering.
- DC4: Give routing rules and three metrics with pass thresholds and commands/pages.

## Constraints

- Flat-rate or hard-capped only; ceiling C$50/month added spend.
- Existing spend: Claude Pro + OpenCode Go + Z.ai Lite = about C$73.64/month.
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST.
- No secrets, workspace IDs, or personal data. Cite current OpenCode docs; flag unverified claims.

## Decisions

- Settled: free first; paid `opencode-go/deepseek-v4.1-flash` only while free is exhausted. Quotas are independent.
- Settled: `ai-pace --route-opencode` routes config on fish launch and 5-min timer; `free-flash-failover.js` switches a running top-level session to paid Go and continues it.
- Settled: no official free-quota API exists. Exhaustion is inferred from session DB `provider.quota` rows and `retryAfterMs`.
- Open: whether doubling the Go pool fixes daily-driver throttling or the cap is structural.

## Current State

- New info: `plans/free-flash-pool-routing.md` (untracked, 2026-12-15). Free is not unlimited; hits write `FreeLimitGoActiveError` with a rolling `retryAfterMs`.
- Live `ai-pace --json`: `free_pool.status = EXHAUSTED`, resets in 20m; past 24h 471 steps, 26,774,178 tokens, 2 hits; last hit `2026-12-16T01:30:00Z`, retry 4,144s (~69m), until `2026-12-16T02:39:04Z`.
- Editor/small/general/explore currently route to paid Go because free is exhausted.
- Go now: 5h 95% left, 7d 53%, 30d 57%; 30d burn multiple 4.01 (THROTTLE); sustainable spend about US$1.24/day.
- Earlier recalc `prompts/gemini-opencode-go-upgrade-recalc.md` (2026-12-14) saw ~555 paid Go steps and 224 free steps in 24h, but assumed free stayed separate and did not model ~69m fallback windows.
- Verify: Go US$10/mo, US$60 monthly / US$30 weekly / US$12 5h; Go Plus US$40/mo, US$120 monthly / US$60 weekly / US$24 5h.

## Evidence and Failed Attempts

- DC1 — open — no decision — Gemini research.
- DC2 — open — free exhausted at 27M tokens / 471 steps; paid share during retry windows unmodeled.
- DC3 — open — prior numbers came from dashboard/memory; verify live.
- DC4 — open — no final rules or thresholds.
- Failure: free tier assumed unlimited — Attempts: 1 — Last evidence: 2 hits/24h, ~69m retry — Changed since: pool detector and failover added — Retry when: paid-fallback load is modeled.

## Artifacts

- `plans/free-flash-pool-routing.md`: auto-routing/failover design and free-limit signal.
- `plans/free-flash-daily-driver-guard.md`: free-first guard, catalog, overrides.
- `prompts/gemini-opencode-go-upgrade-recalc.md`: prior question, pools, 24h usage, arithmetic.
- `dot_local/bin/executable_ai-pace`: quotas, pool detection, routing.
- `plans/flat-rate-model-stack-routing.md`: existing stack policy.

## Blockers

- Unknown — no official free-quota API; retry window length may vary.
- Unknown — pool sharing and token-vs-request metering need docs confirmation.

## Ordered Next Actions

1. Owner: Gemini — Action: fetch OpenCode pricing/limits docs; verify Go/Go Plus numbers, sharing, metering. — Expected: cited corrected table. — Stop if: docs conflict irreconcilably with dashboard.
2. Owner: Gemini — Action: model weekly paid Go spend under free-first routing, including ~69m fallback per free hit, from 471 steps/27M tokens/2 hits. — Expected: C$/month estimate and whether Go monthly exhausts. — Stop if: evidence too incomplete; state assumptions.
3. Owner: Gemini — Action: answer DC1-DC4 with one recommendation. — Expected: yes/no on Go Plus, C$/month, routing rule, 3 metrics. — Stop if: missing fact changes answer.
