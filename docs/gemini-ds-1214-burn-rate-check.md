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

## Current setup (2026-12-16 18:49 EST)

- Paid model: `opencode-go/deepseek-v4.1-flash` at low effort, called ds-1214. Assumed list rates (verify): US$0.15/M input, US$0.003/M cache-read, US$0.60/M output.
- Free model: `opencode/deepseek-v4.1-flash-free` ($0). Routing: free first; paid Go fallback only when free is exhausted or the 24h free-track buffer is reached. Free and paid quotas are independent.
- Free quota detection: no official API; exhaustion is inferred from OpenCode session DB quota rows and retry windows, not a vendor dashboard.
- Swarm setup: 3-6 parallel worker clones (max 8), each writer in its own worktree/branch; coordinator is Sonnet medium, workers are ds-1214 low. Swarm usage is not separately tagged in logs, so state assumptions explicitly.

### OpenCode Go now

| Window | Left | Pace vs sustainable | Raw status / reset |
|---|---|---|---|
| 5h | 96% | 0.23x | ON PACE, resets 21:44 EST |
| 7d | 40% | 0.52x | SURPLUS, resets 2026-12-20 19:00 EST |
| 30d | 51% | 0.86x | ON PACE, resets 2027-01-12 13:36 EST |

- Dashboard 30-day cycle burn: 15.23%/day vs 1.90%/day sustainable (US$1.14/day). The dashboard labels Go ON PACE because the ratio is 0.86x; the 15.23%/day figure is a spending-rate estimate skewed by the recent spike, not a projected depletion date by itself.
- Pool hypothesis (fits local model, not vendor-confirmed): one shared Go pool priced at list rate: US$60/month, US$30/week, US$12/5h. Go Plus is assumed US$40/month = C$65.20 (+C$48.90/month upgrade) with US$120/month, US$60/week, US$24/5h, US$4/day ceiling, requests 1180/month, 590/week, 318/5h. Pools, sharing and request metering are unverified.

### Free ds-1214 pool now

| Metric | Value |
|---|---|
| Status | EXHAUSTED |
| 24h limit estimate | 26.5M tokens / 461 steps |
| 24h usage | 428 steps, 25.18M tokens, 7 limit hits |
| Reset | 2026-12-16 23:55 UTC (18:55 EST, ~6m from snapshot) |
| Today's free routing | 0 free steps, 4 exhaustion hits, 200.03 fallback minutes |

### Other lanes

| Lane | Window | Left | Pace vs sustainable | Status |
|---|---|---|---|---|
| Claude Pro | 5h / 7d | 69% / 54% | 1.50x / 0.25x | 5h THROTTLE, 7d SURPLUS |
| Z.ai Lite | 5h / 7d | 92% / 58% | 0.14x / 0.94x | SURPLUS / ON PACE (off-peak 0.5x) |
| Codex Free | 720h | 79% | 1.46x | THROTTLE, resets 2027-01-11 11:14 EST |

### Measured ds-1214 history

From local `usage-history` and OpenCode DB; paid = `opencode-go/deepseek-v4.1-flash`, free = `opencode/deepseek-v4.1-flash-free`.

| Day | Paid steps | Paid tokens | Paid modeled US$ | Free steps | Free tokens | Free hits / fallback |
|---|---|---|---|---|---|---|
| 12-13 | 312 | 20.3M | 0.30 | 0 | 0 | 0 / 0m |
| 12-14 | 555 | 89.5M | 0.85 | 224 | 17.5M | 0 / 0m |
| 12-15 | 870 | 59.8M | 1.69 | 488 | 27.9M | 3 / 139.4m |
| 12-16 (partial, 18:49) | 3,117 | 190.3M | 4.07 | 0 | 0 | 4 / 200.0m |

- Rolling 24h OpenCode DB query at the snapshot: paid ds-1214 3,981 steps, 247.8M tokens, US$4.80 modeled; free ds-1214 445 steps, 26.1M tokens; Z.ai glm-5.4 61 steps; glm-5.3 3 steps.
- Today's paid step count is ~10x 12-13 and paid modeled spend is ~13x. The free pool exhausted early and gave 0 free steps today while paid absorbed the fallback.

## What to calculate

1. Verify official free, Go and Go Plus terms: price, 5h/weekly/monthly pools or request caps, whether pools are shared across models, how tokens/requests are metered, and whether any ds-1214-specific top-up or credit exists. Cite official URLs and the date read.
2. Separate two readings of "burn rate": the dashboard's 30-day cycle average 15.23%/day (vs 1.90%/day sustainable, 0.86x pace, ON PACE) and today's measured spike (3,117 paid steps, 190.3M tokens, US$4.07 modeled). Project Go exhaustion under both today's spike rate and the recent 3-day average, naming the binding window; state whether 15.23%/day is a misleading metric here.
3. Show how much of today's paid load came from the free pool being EXHAUSTED (200m fallback) versus normal paid steady-state, and whether fixing/routing around free exhaustion would remove the apparent burn problem.
4. Compare: stay on Go only; upgrade to Go Plus; add a separate flat-rate plan; or drop another plan and redirect that money. For each, give exact all-in C$/month including HST and the ds-1214 capacity it buys (steps/day and tokens/day at observed context size), plus when it is not worth paying.
5. Recommend a daily operating envelope: context ceiling per worker, max concurrent swarm workers, daily paid step/token budget, and when to wait for free reset or use Z.ai off-peak instead of paying.
6. Give a 7-day check with exact thresholds readable from `ai-pace --details` or `ai-pace --json`, including keep/cancel conditions.

## Ask

1. One recommendation: stay on the current plan, upgrade, or add/switch plans. State exact C$/month and the routing rules that go with it.
2. Show the arithmetic for the 0.86x Go pace versus 15.23%/day burn, and say which single metric should drive the decision.
3. Give the cheapest workable option if another plan is needed, and the single trigger threshold that would make you add it.
4. List the 7-day keep/cancel thresholds from `ai-pace --json`.
5. Which single number in this document would have to be wrong for your recommendation to fail?

## Reuse boundary

This prompt is tied to the 2026-12-16 18:49 EST snapshot. If the decision changes after a later snapshot, save a new diagnostic file with the new timestamp rather than editing these measured numbers in place; link the older file as history.
