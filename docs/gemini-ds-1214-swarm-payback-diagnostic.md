# Diagnostic: at ~0.9x pace on OpenCode Go, what plan would let me hammer more ds-1214?

Paste this to Gemini. It asks what paid plan or limit envelope I would need to push much more ds-1214 throughput than I use now, given OpenCode Go shows ~0.9x monthly pace and I am not running nightly jobs. All numbers are measured from local logs/dashboard unless marked unverified. Research current prices and limits on the web; cite URLs with the date read; mark missing facts as unverified; do not fill gaps from memory.

## Question

1. At ~0.9x monthly pace on Go (49% monthly left, 25.9 days left), how much more ds-1214 usage can the current free + Go stack absorb before any upgrade is needed?
2. If I want to "hammer" more ds-1214 throughput, what is the cheapest plan or limit envelope that supports it, in exact all-in C$/month? Compare staying on Go, Go Plus, another flat-rate ds-1214 option, and adding a second paid plan.
3. Quantify the extra load in explicit units: concurrent workers, steps/day, tokens/day, and swarm sessions/week. Show usable ds-1214 tokens or worker-hours per C$ for each option.
4. Give one recommendation with routing rules and a 7-day keep/cancel check, including what changes if the limited-time free promo ends.

## Constraints

- Existing paid stack: Claude Pro, OpenCode Go, Z.ai Lite, about C$73.64/month total. Treat any added spend as separate; prior ceiling was C$50/month new spend, so show both "under C$50 extra" and "best overall if over".
- Flat-rate or hard-capped prepaid only. No uncapped pay-as-you-go. Must work from a Linux terminal through OpenCode.
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST.
- No secrets, workspace IDs, message bodies, or personal data. Aggregate numbers only.
- No nightly or scheduled jobs are running. Measured workload is ad-hoc interactive + swarm bursts, not a recurring nightly batch; do not model it as scheduled nightly load.
- The free tier is a limited-time promo; flag expiry or pricing risk separately from steady-state math.

## Current setup (2026-12-17 14:52 EST)

- Free model: `opencode/deepseek-v4.1-flash-free` ($0), 200k context / 32k output, no published rate cap, limited-time promo.
- Paid model: `opencode-go/deepseek-v4.1-flash` at low effort (`opencode-go/deepseek-v4.1-flash#low`), called ds-1214.
- Routing: free first; paid Go fallback only when free is exhausted or the 24h free-track buffer is reached. `ai-pace --route-opencode` updates editor/subagent config on launch and a 5-minute timer; failover plugin switches a running top-level session to paid Go and continues. Free and paid quotas are independent.
- Free quota detection: no official API. Exhaustion is inferred from OpenCode session DB `provider.quota` rows with `FreeLimitGoActiveError` and `retryAfterMs`.
- Swarm setup: `xqc-swarm` uses 3–6 parallel worker clones (max 8), each writer in its own worktree/branch; coordinator is Sonnet medium, workers are ds-1214 low. Swarm usage is not separately tagged in logs, so state assumptions explicitly.

### Free ds-1214 pool now

| Metric | Value |
|---|---|
| Status | BUFFER (routing to paid Go) |
| 24h limit estimate | 23,436,187 tokens / 392 steps |
| 24h usage | 238 steps, 13,776,541 tokens, 2 hits |
| Remaining in 24h track | ~9.5M tokens / ~151 steps |
| Buffer until | 2026-12-17 20:13 UTC (resets in ~21m) |
| Read | Free pool gives roughly 392 steps/day before fallback, regardless of monthly paid plan |

### OpenCode Go now

| Window | Left | Pool | burn_multiple | Raw status |
|---|---|---|---|---|
| 5h | 93% | US$12 | 0.1023 | SURPLUS |
| 7d | 36% | US$30 | 0.5095 | SURPLUS |
| 30d | 49% | US$60 | 0.8858 | ON PACE |

- Monthly window: 25.9 days left; sustainable rate shown as 1.888%/day (US$1.13/day). `daily_burn_pct` is 12.58%/day, which conflicts with `burn_multiple` 0.8858 ON PACE and 49% remaining; treat this inconsistency as unverified until the dashboard definition is confirmed. Do not assume the 12.58%/day figure is a steady state.
- Plan price: US$10/month = C$16.30.
- Go Plus assumptions to verify: US$40/month = C$65.20 (+C$48.90/month upgrade); pools US$120/month, US$60/week, US$24/5h; daily ceiling US$4; request caps 1,180/month, 590/week, 318/5h. Pools are assumed shared at list-rate USD; request metering and sharing are unverified.

### Measured OpenCode workload

From `~/.local/share/opencode/opencode.db` and `ai-pace --json`:

| Window | Total steps | Paid ds-1214 steps | Free ds-1214 steps | Z.ai glm-5.4 steps | Other steps | Total tokens | Modeled DeepSeek list cost |
|---|---|---|---|---|---|---|---|
| 24h | 2,988 | 2,684 | 243 | 61 | 0 | 175.2M | US$3.92 |
| 3d | 7,221 | 5,288 | 838 | 884 | 211 (incl. 207 Kimi) | 457.3M | US$10.30 |

- 24h paid ds-1214 steps are already ~6.7x the free pool's ~392-step daily ceiling, so most paid usage is fallback/burst, not free-track spillover alone.
- The 3-day window includes one 207-step Kimi run and experiment-heavy work; treat it as a high estimate, not steady state.
- No nightly job is consuming quota; measured load follows interactive sessions and swarm bursts.
- Assumed ds-1214 list rates used locally (verify): US$0.15/M input, US$0.003/M cache-read, US$0.60/M output.
- Local session cost model: 15-turn slice US$0.29, 25-turn interactive US$0.53, 50-turn marathon US$1.36.

## What to calculate

1. Verify the official free, Go, and Go Plus terms: price, 5h/weekly/monthly pools or request caps, whether pools are shared across models, how tokens/requests are metered, and whether any ds-1214-specific top-up or credit option exists. Cite official URLs and the date read.
2. Reconcile the Go monthly pace math: 49% left with 25.9 days left vs `burn_multiple` 0.8858 vs 12.58%/day burn. State which definition makes 0.8858 correct and how much paid ds-1214 capacity remains at that pace.
3. With no nightly jobs, estimate how much more interactive + swarm ds-1214 load Go absorbs before the monthly or 7d window binds. Convert to extra steps/day, tokens/day, concurrent workers, and sessions/week from the current 0.9x baseline.
4. Build a break-even table comparing: stay on Go, upgrade to Go Plus, add another flat-rate plan/top-up, or drop another plan and redirect that money. For each option compute the extra ds-1214 load required to justify its marginal C$/month (workers, steps/day, tokens/day, sessions/week), usable tokens or worker-hours per C$, and when it is not worth paying.
5. Recommend a swarm operating envelope that lets me hammer more ds-1214 while staying inside the recommended plan: max concurrent workers, context per worker, turns or hours per session, daily step/token budget, and when to wait for free reset or use Z.ai off-peak.
6. Give a 7-day check with exact thresholds readable from `ai-pace --details` or `ai-pace --json` (monthly remaining %, 7d remaining %, burn_multiple, free-track status), pass/cancel conditions, and the one number in this doc that would falsify the recommendation.

## Reuse boundary

- Snapshot timestamp: 2026-12-17 14:52 EST. Append a new dated snapshot or create a new file when the decision changes.
- The free-track estimate and plan terms can change; re-run `ai-pace --json` before trusting any quota figure.
