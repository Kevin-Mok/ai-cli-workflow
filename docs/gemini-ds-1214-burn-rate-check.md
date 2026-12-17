# Diagnostic: is ds-1214 burn rate high enough to need another paid plan?

Paste this to Gemini. It asks whether the current ds-1214 setup (OpenCode Go plus the free-first pool) still holds at today's burn rate or needs another paid plan, and what thresholds would change that answer. All numbers are measured from local logs/dashboard at the timestamp below unless marked unverified. Research current prices and limits on the web; cite URLs with the date read; mark missing facts as unverified; do not fill gaps from memory.

## Question

1. Based on ds-1214's actual burn rate, do I need another paid plan now, or is the current Go plan plus routing enough? If not now, which single threshold would trigger adding or upgrading a plan, and what is the cheapest workable option in exact all-in C$/month?

## Constraints

- Existing paid stack: Claude Pro, OpenCode Go (US$10/month = C$16.30), Z.ai Lite. Any added spend is separate; prior ceiling was C$50/month new spend, so show both "under C$50 extra" and "best overall if over".
- Flat-rate or hard-capped prepaid only. No uncapped pay-as-you-go. Must work from a Linux terminal through OpenCode.
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST.
- No secrets, workspace IDs, message bodies, raw prompts, file paths, or personal data. Aggregate numbers only.
- The free ds-1214 pool is a limited-time promo; flag expiry or pricing risk separately from steady-state math.
- Go Plus figures below are assumptions to verify, not vendor-confirmed terms.

## Current setup (2026-12-16 20:28 EST)

- Paid model: `opencode-go/deepseek-v4.1-flash` at low effort, called ds-1214. Assumed list rates (verify): US$0.15/M input, US$0.003/M cache-read, US$0.60/M output.
- Free model: `opencode/deepseek-v4.1-flash-free` ($0). Routing: free first; paid Go fallback only when free is exhausted or the 24h free-track buffer is reached. Free and paid quotas are independent.
- Free quota detection: no official API; exhaustion is inferred from OpenCode session DB quota rows and retry windows, not a vendor dashboard.
- Swarm setup: 3-6 parallel worker clones (max 8), each writer in its own worktree/branch; coordinator is Sonnet medium, workers are ds-1214 low. Swarm usage is not separately tagged in logs, so state assumptions explicitly.

### OpenCode Go now

| Window | Left | Pace vs sustainable | Raw status / reset |
|---|---|---|---|
| 5h | 92% | 0.15x | SURPLUS, resets 21:44 EST |
| 7d | 39% | 0.54x | SURPLUS, resets 2026-12-20 19:00 EST |
| 30d | 51% | 0.89x | ON PACE, resets 2027-01-12 13:36 EST |

- Dashboard 30-day cycle burn: 14.91%/day vs 1.91%/day sustainable (US$1.15/day). The dashboard labels Go ON PACE because the ratio is 0.89x; the 14.91%/day figure is a spending-rate estimate skewed by the recent spike, not a projected depletion date by itself.
- Pool hypothesis (fits local model, not vendor-confirmed): one shared Go pool priced at list rate: US$60/month, US$30/week, US$12/5h. Go Plus is assumed US$40/month = C$65.20 (+C$48.90/month upgrade) with US$120/month, US$60/week, US$24/5h, US$4/day ceiling, requests 1180/month, 590/week, 318/5h. Pools, sharing and request metering are unverified.

### Free ds-1214 pool now

| Metric | Value |
|---|---|
| Status | FREE / ON_TRACK (retry window elapsed 20:26 EST) |
| 24h limit estimate | 23.4M tokens / 392 steps |
| 24h usage | 20 completed steps, 1.28M tokens, 8 limit hits |
| Last hit / reset | 2026-12-17 00:12 UTC (19:12 EST); retry window elapsed 01:26 UTC (20:26 EST) |
| Today's free routing | 0 free steps, 5 exhaustion hits, 273.37 fallback minutes |

### Other lanes

| Lane | Window | Left | Pace vs sustainable | Status |
|---|---|---|---|---|
| Claude Pro | 5h / 7d | 55% / 53% | 0.64x / 0.24x | SURPLUS / SURPLUS |
| Z.ai Lite | 5h / 7d | 92% / 58% | 0.09x / 0.92x | SURPLUS / ON PACE (off-peak 0.5x) |
| Codex Free | 720h | 79% | 1.44x | THROTTLE, resets 2027-01-11 11:14 EST |

### Measured ds-1214 history

From local `usage-history` and OpenCode DB; paid = `opencode-go/deepseek-v4.1-flash`, free = `opencode/deepseek-v4.1-flash-free`.

| Day | Paid steps | Paid tokens | Paid modeled US$ | Free steps | Free tokens | Free hits / fallback |
|---|---|---|---|---|---|---|
| 12-13 | 312 | 20.3M | 0.30 | 0 | 0 | 0 / 0m |
| 12-14 | 555 | 89.5M | 0.85 | 224 | 17.5M | 0 / 0m |
| 12-15 | 870 | 59.8M | 1.69 | 488 | 27.9M | 3 / 139.4m |
| 12-16 (partial, 20:28) | 3,426 | 210.8M | 4.56 | 0 | 0 | 5 / 273.4m |

- Rolling 24h OpenCode DB query at the snapshot: paid ds-1214 4,021 steps, 251.2M tokens, US$5.69 modeled; free ds-1214 14 steps, 0.9M tokens; Z.ai glm-5.4 61 steps; glm-5.3 3 steps.
- Today's paid step count is ~11x 12-13 and paid modeled spend is ~15x. The free pool exhausted early and gave 0 free steps today while paid absorbed the fallback.

## What to calculate

1. Verify official free, Go and Go Plus terms: price, 5h/weekly/monthly pools or request caps, whether pools are shared across models, how tokens/requests are metered, and whether any ds-1214-specific top-up or credit exists. Cite official URLs and the date read.
2. Separate two readings of "burn rate": the dashboard's 30-day cycle average 14.91%/day (vs 1.91%/day sustainable, 0.89x pace, ON PACE) and today's measured spike (3,426 paid steps, 210.8M tokens, US$4.56 modeled). Project Go exhaustion under both today's spike rate and the recent 3-day average, naming the binding window; state whether 14.91%/day is a misleading metric here.
3. Show how much of today's paid load came from the free pool being EXHAUSTED (273m fallback) versus normal paid steady-state, and whether fixing/routing around free exhaustion would remove the apparent burn problem.
4. Compare: stay on Go only; upgrade to Go Plus; add a separate flat-rate plan; or drop another plan and redirect that money. For each, give exact all-in C$/month including HST and the ds-1214 capacity it buys (steps/day and tokens/day at observed context size), plus when it is not worth paying.
5. Recommend a daily operating envelope: context ceiling per worker, max concurrent swarm workers, daily paid step/token budget, and when to wait for free reset or use Z.ai off-peak instead of paying.
6. Give a 7-day check with exact thresholds readable from `ai-pace --details` or `ai-pace --json`, including keep/cancel conditions.

## Ask

1. One recommendation: stay on the current plan, upgrade, or add/switch plans. State exact C$/month and the routing rules that go with it.
2. Show the arithmetic for the 0.89x Go pace versus 14.91%/day burn, and say which single metric should drive the decision.
3. Give the cheapest workable option if another plan is needed, and the single trigger threshold that would make you add it.
4. List the 7-day keep/cancel thresholds from `ai-pace --json`.
5. Which single number in this document would have to be wrong for your recommendation to fail?

## Reuse boundary

This prompt is tied to the 2026-12-16 20:28 EST snapshot. If the decision changes after a later snapshot, save a new diagnostic file with the new timestamp rather than editing these measured numbers in place; link the older file as history.
