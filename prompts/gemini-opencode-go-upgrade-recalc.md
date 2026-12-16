# Recalculate: does OpenCode Go Plus fix the throttling, or do I hit the 5h cap anyway?

Paste this to Gemini. It rechecks an earlier recommendation to upgrade OpenCode Go (US$10) to Go Plus (US$40) so a stronger model can be the interactive daily driver. I doubt the upgrade helps: I hit the 5h cap while using cheap models (DeepSeek Flash and free tiers) all day, not while using Kimi. Decide from the measurements below whether Go Plus removes the throttle or whether the cap gets hit regardless. All numbers are measured from my local logs and quota endpoints unless marked unverified. Research current prices on the web; do not fill gaps from memory.

## Question

1. With the usage pattern below, does Go Plus clear the 5h, weekly and monthly limits, or do I hit the 5h cap regardless of the plan?
2. If Go Plus does not fix it, what does: change the routing (keep the expensive model out of the shared pool), drop to a cheaper plan, or something else?
3. Give one recommendation with a C$/month figure, all-in (USD converted at today's rate plus 13% Ontario HST). New spend ceiling is C$50/month on top of the Claude Pro, OpenCode Go and Z.ai Lite I already pay for (about C$73.64/month). Flat-rate or hard-capped plans only, working from a Linux terminal through OpenCode.

## Live quota table (2026-12-14 21:24 EST, from my dashboard `ai-pace`)

| Lane | Left | Resets in | Lane status | Burn multiple (worst window) | Projected to run out before reset |
|---|---|---|---|---|---|
| OpenCode Go | 5h 0% · 7d 55% · 30d 59% | 53m (5h) | THROTTLE | 5.47 (30d) | no |
| Z.ai Lite | 5h 75% · 7d 80% | 1h 44m (5h) | THROTTLE | 1.14 (7d) | yes |
| Codex Free | 720h 80% | 27d 13h | THROTTLE | 2.48 | yes |
| Claude Pro | 5h 96% · 7d 69% | 45m (5h) | USE NOW (EXPIRING) | n/a | no |

The dashboard shows Throttle on every paid lane, but that label is a projection, not a rate limit being applied right now. My dashboard sets THROTTLE when either (a) the provider's own forecast names the window as projected to be exhausted, or (b) my pace is more than 1.25x the sustainable pace. Only the 5h window on OpenCode Go is actually empty. Tell me if you read the provider statuses differently.

### OpenCode Go, every window (raw)

| Window | Left | Resets | Burn multiple (mine) | Provider status |
|---|---|---|---|---|
| 5h (`rolling`) | 0% | 22:18:44 EST | 1.22 | ON PACE |
| 7d (`weekly`) | 55% | 2026-12-20 19:00 EST | 2.86 | THROTTLE |
| 30d (`monthly`) | 59% | 2027-01-12 13:36 EST | 5.47 | THROTTLE |

- Sustainable spend for the month: US$1.23/day (2.06% of the monthly pool per day). Observed cycle pace: 30.95%/day, about US$4.64/day on Go, or US$18.57/day if the same share is read against Go Plus.
- At that pace the monthly pool empties in about 1.9 days of use and the weekly pool in under 2 days.
- Interactive model in that window: `opencode-go/minimax-m4`. Go daily-burn alarm threshold in my dashboard: 3.3%/day.

## Plan limits I am using (verify these)

| | Go | Go Plus |
|---|---|---|
| Price | US$10/mo (C$16.30) | US$40/mo (C$65.20), +C$48.90/mo to upgrade |
| Monthly pool | US$60 | US$120 |
| Weekly pool | US$30 | US$60 |
| 5h pool | US$12 | US$24 |
| Daily ceiling | US$2 | US$4 |
| Requests (30d / 7d / 5h) | 588 / 294 / 158 | 1180 / 590 / 318 |
| FX used | 1.4425 USD/CAD, HST 13% | same |

Unverified: whether all models on the plan share one pool, whether the pool is metered in tokens at the list prices below, and whether the request counts are a separate cap.

## What I actually used in the last 24 hours

| Model | Steps | Notes |
|---|---|---|
| DeepSeek V4.1 Flash via `opencode-go` | 555 | cheap model, on the Go plan |
| DeepSeek free tier | 224 | not on Go |
| GLM-5.4 (Z.ai) | 187 | not on Go |
| GLM-5.3 (Z.ai) | 42 | not on Go |
| Kimi K3.1 Pro | 207 | rolling 24h cost US$12.01 (50.0M cache-read tokens) |
| MiniMax M4 | 1 | rolling 24h cost US$0.02 |

Total: 1,216 steps, 175.73M tokens. Spend in the empty 5h window: about US$0 on MiniMax and Kimi. The drain came from DeepSeek Flash under `opencode-go`.

Longer Kimi and MiniMax spend: Kimi US$16.50 over 7d and US$35.40 over 30d; MiniMax US$4.12 over 7d and US$8.85 over 30d.

List prices per million tokens (in / cache read / out), unverified against the vendor pages: DeepSeek V4.1 Flash US$0.15 / 0.003 / 0.60; MiniMax M4 US$0.80 / 0.05 / 3.10; Kimi K3.1 Pro US$2.00 / 0.20 / 10.00.

## The arithmetic that makes me doubt the upgrade

1. **The 5h pool emptied with cheap models.** It hit 0% while Kimi and MiniMax spend inside that window was about US$0. At list prices, all 175.73M tokens over the whole 24h cost at most a few dollars on DeepSeek Flash, which is well under the US$12 5h pool. So either the plan meters requests rather than tokens at list prices, or DeepSeek under `opencode-go` is priced differently from the vendor page. Explain which, because it decides whether Go Plus's larger pool is even the right unit.
2. **Doubling the pools halves the burn multiples, and they are still over the line.** Same pace on Go Plus: 30d about 2.7x, 7d about 1.4x. Both stay above my 1.25x throttle line. Go Plus's sustainable spend is about US$2.46/day against an observed US$4.64/day.
3. **Kimi alone breaks both daily ceilings.** US$12.01 in 24h against US$2 (Go) or US$4 (Go Plus) per day. A full day of Kimi costs about US$12, so US$40 buys about 3.3 Kimi-days a month. A 50-turn Kimi session costs US$1.36; a 25-turn session US$0.53; a 15-turn session US$0.29. The same sessions on MiniMax cost US$0.39 / 0.15 / 0.08.
4. **Replaying 3 days of my real workload (2,642 steps, 334.09M tokens, of which 322.41M are cache reads)** costs US$30.55 on Kimi, US$3.71 on DeepSeek and US$29.30 on a Kimi/MiniMax hybrid. One month of that is 10x: on Go that is 0.57x of the pool for Kimi, on Go Plus 1.14x. So a month of all-Kimi is just over the Go Plus pool, and that is before any other model spends from it.
5. **A stronger daily driver makes it worse, not better.** Upgrading to run Kimi all day raises the pace by about 2.5x over today's, and today's pace already exhausts the monthly pool in 2 days.

Known flaw in my model: MiniMax is costed against its own US$15/month Go pool (US$3 per 5h) while Kimi is costed against the shared US$60 pool. I have not confirmed from OpenCode's docs that the pools are separate. If they are shared, items 3 and 4 understate the drain.

## Ask

1. Confirm or correct the Go and Go Plus pool, ceiling and request numbers from OpenCode's current pricing page, and state whether the pools are shared across models and metered in tokens or requests.
2. Resolve item 1: what emptied the 5h pool when the expensive models were idle? Say what evidence would settle it if the numbers cannot.
3. Answer the question directly: with this usage, does Go Plus stop the throttling, yes or no, and which window caps first?
4. Give one recommendation with a C$/month figure: Go Plus, stay on Go, or another flat-rate option, plus the routing rule for which model handles interactive work and which handles background work.
5. List the three numbers I should check after 7 days to confirm the recommendation is working, each with a pass threshold and the command or page to read it from (`ai-pace --details`, `ai-pace --model-bench`, or the provider's usage page).
6. Tell me if any of the dashboard's Throttle labels above are wrong given the raw window data, and which lane I should be using right now.
