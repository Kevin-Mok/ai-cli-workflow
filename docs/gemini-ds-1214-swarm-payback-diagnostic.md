# Diagnostic: do I need more paid ds-1214, and how much swarm load justifies paying more?

Paste this to Gemini. It asks whether my current free-first ds-1214 setup plus OpenCode Go needs more paid ds-1214 capacity, and what swarm workload would be needed to justify paying more. All numbers are measured from local logs/dashboard unless marked unverified. Research current prices and limits on the web; cite URLs with the date read; mark missing facts as unverified; do not fill gaps from memory.

## Question

1. Do I actually need more paid ds-1214 capacity, or can routing, context caps, and the free-first pool handle a realistic swarm load?
2. If more paid capacity is justified, what is the cheapest workable option, in exact all-in C$/month?
3. How much swarm work must I push before paying more beats staying on the current stack? Quantify break-even in explicit units: concurrent workers, worker-hours/day, steps/day, tokens/day, and swarm sessions/week; report the monthly marginal cost and usable tokens or worker-hours per C$.
4. Give one recommendation with routing rules and a 7-day cancel/keep check.

## Constraints

- Existing paid stack: Claude Pro, OpenCode Go, Z.ai Lite, about C$73.64/month total. Treat any added spend as separate; prior ceiling was C$50/month new spend, so show both "under C$50 extra" and "best overall if over".
- Flat-rate or hard-capped prepaid only. No uncapped pay-as-you-go. Must work from a Linux terminal through OpenCode.
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST.
- No secrets, workspace IDs, message bodies, or personal data. Aggregate numbers only.
- The current free tier is a limited-time promo; flag expiry or pricing risk separately from steady-state math.

## Current setup (2026-12-16 14:31 EST)

- Free model: `opencode/deepseek-v4.1-flash-free` ($0), 200k context / 32k output, no published rate cap, limited-time promo.
- Paid model: `opencode-go/deepseek-v4.1-flash` at low effort (`opencode-go/deepseek-v4.1-flash#low`), called ds-1214.
- Routing: free first; paid Go fallback only when free is exhausted or the 24h free-track buffer is reached. `ai-pace --route-opencode` updates editor/subagent config on launch and a 5-minute timer; failover plugin switches a running top-level session to paid Go and continues. Free and paid quotas are independent.
- Free quota detection: no official API. Exhaustion is inferred from OpenCode session DB `provider.quota` rows with `FreeLimitGoActiveError` and `retryAfterMs`; recent retry window ~69 minutes.
- Swarm setup: `xqc-swarm` uses 3–6 parallel worker clones (max 8), each writer in its own worktree/branch; coordinator is Sonnet medium, workers are ds-1214 low. Swarm usage is not separately tagged in logs, so state assumptions explicitly.

### Free ds-1214 pool now

| Metric | Value |
|---|---|
| Status | BUFFER (routing to paid Go) |
| 24h limit estimate | 26,542,578 tokens / 463 steps |
| 24h usage | 463 steps, 26.5M tokens, 6 limit hits |
| Reset / buffer until | 2026-12-16 22:48 UTC (~3h 17m) |
| Read | Free pool gives roughly 463 steps/day before fallback, regardless of monthly paid plan |

### OpenCode Go now

| Window | Left | Pool (assumed) | Raw status |
|---|---|---|---|
| 5h | 91% | US$12 | SURPLUS |
| 7d | 46% | US$30 | SURPLUS |
| 30d | 54% | US$60 | SURPLUS |

- Plan price: US$10/month = C$16.30. Dashboard cycle burn is 15.14%/day vs 2.00%/day sustainable, marked informational because earlier Kimi days skew the 30d average.
- Go Plus assumptions to verify: US$40/month = C$65.20 (+C$48.90/month upgrade); pools US$120/month, US$60/week, US$24/5h; daily ceiling US$4; request caps 1180/month, 590/week, 318/5h. Pools are assumed shared at list-rate USD; request metering and sharing are unverified.

### Measured OpenCode workload

From `~/.local/share/opencode/opencode.db` and `ai-pace --json`:

| Window | Total steps | Paid ds-1214 steps | Free ds-1214 steps | Z.ai glm-5.4 steps | Other steps | Total tokens | Modeled DeepSeek list cost |
|---|---|---|---|---|---|---|---|
| 24h | 3,203 | 2,231 | 480 | 489 | 3 (glm-5.3) | 183.6M | US$4.84 |
| 3d | 5,119 | 3,066 | 712 | 1,010 | 331 (incl. 207 Kimi) | 418.6M | US$7.79 |

- 24h paid ds-1214 steps are already ~4.8x the free pool's ~463-step daily ceiling.
- The 3-day window is weekend/experiment-heavy and includes one 207-step Kimi run; treat it as a high estimate, not steady state.
- Assumed ds-1214 list rates used locally (verify): US$0.15/M input, US$0.003/M cache-read, US$0.60/M output.

## What to calculate

1. Verify the official free, Go, and Go Plus terms: price, 5h/weekly/monthly pools or request caps, whether pools are shared across models, how tokens/requests are metered, and whether any ds-1214-specific top-up or credit option exists. Cite official URLs and the date read.
2. Determine whether current usage exceeds what free-first plus Go can absorb. Show paid-Go monthly consumption including ~69-minute fallback windows after free hits, using both the 24h and 3d workloads; give the projected exhaustion date under each and name the binding window.
3. Build a break-even table comparing: stay on Go, upgrade to Go Plus, add another flat-rate plan/top-up, or drop another plan and redirect that money. For each option compute the swarm load required to justify its marginal C$/month: concurrent workers, worker-hours/day, steps/day, tokens/day, and sessions/week; also show usable tokens or worker-hours per C$ and when it is not worth paying.
4. Recommend a swarm operating envelope: max concurrent workers, context per worker, turns or hours per session, daily step/token budget, and when to wait for free reset or use Z.ai off-peak instead of paying.
5. Give a 7-day check with exact thresholds I can read from `ai-pace --details` or `ai-pace --json`, including pass/cancel conditions and the one number in this doc that would falsify the recommendation.
