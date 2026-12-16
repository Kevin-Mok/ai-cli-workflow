# Recalculate: is OpenCode Go Plus justified when every lane shows throttled?

Paste this to Gemini. You earlier recommended upgrading OpenCode Go (US$10) to Go Plus (US$40, about C$65.20 with 13% Ontario HST) so one model can become my daily driver. My dashboard (`ai-pace`) now shows all three lanes throttled, but I ran only cheap models all day. Recheck the recommendation against the data below. All numbers are measured from my local logs unless marked unverified. Check current prices and limits on the web; do not fill gaps from memory.

## Question

Does the data justify Go Plus at C$65.20/month, or is the throttle a routing and context problem that Go Plus only delays? Give one recommendation with the exact monthly C$ and the routing that goes with it.

## Snapshot (Mon 2026-12-14 21:24 EST, `ai-pace --json`)

| Lane | Window | Left | Pace vs sustainable | Status |
|---|---|---|---|---|
| OpenCode Go | 5h | 0% (resets 22:18 EST) | | THROTTLE |
| OpenCode Go | 7d | 55% | 2.86x | THROTTLE |
| OpenCode Go | 30d | 59% (resets 2027-01-12) | 5.47x (30.95%/day vs 2.06%/day, US$1.23/day) | THROTTLE |
| Codex Free | 720h | 80% | 2.5x | THROTTLE |
| Z.ai Lite | 5h | 75% | | throttled |
| Z.ai Lite | weekly | 80% | 1.14x | throttled |
| Claude Pro | 5h / 7d | 96% / 69% | | OK |

The dashboard shows the worst window per lane. That is why Go reads THROTTLE while its 5h window is empty and the 7d and 30d windows sit at 2.9x and 5.5x pace.

## What actually ran (24h, from `~/.local/share/opencode/opencode.db`)

| Model | Steps in 24h | List cost |
|---|---|---|
| deepseek-v4.1-flash | 555 | part of under $2 with the free model |
| deepseek-v4.1-flash-free | 224 | $0 |
| zai glm-5.4 | 184 | on the Z.ai plan, not Go |
| opencode-go/glm-5.3 | 42 | |
| kimi-k3.1-pro | 207 | $12.01 |
| minimax-m4 | 1 | |

- One Kimi K3.1 Pro run (17:10-17:49, 207 steps, 50.6M tokens, 98.8% cache reads, median context 251k) cost $12.01 at list price. That is the whole US$12 5-hour pool plus 40 points of the weekly pool.
- DeepSeek Flash and the free model cost under $2 all day combined.
- Three-day replay: 2,639 steps, 334M tokens. At list price that is $30.51 on MiniMax M4, $105.43 on Kimi, $3.71 on DeepSeek.
- Guardrail that fired: Kimi rolling 24-hour spend $12.01 against caps of $2/day and $4/day, plus 5h under 25%. The 30.95%/day cycle figure is flagged informational only; it is not a MiniMax or Kimi trigger.
- The 19:00 UTC auto-sync already switched my default model to `opencode/deepseek-v4.1-flash-free`.

So today's throttle comes from one 35-minute run, not from the all-day workload.

## Pool hypothesis (fits the data, not vendor-confirmed)

One shared Go pool priced at list rate: US$60/month, US$30/week, US$12 per 5 hours. Go Plus is assumed to be $120/$60/$24. Plan constants in my tool are US$10 (C$16.30) for Go and US$40 (C$65.20) for Go Plus.

## Why I doubt Go Plus solves it

1. **A 250k-context Kimi session scales with the plan.** At 5.9 steps/minute and $0.058 a step, a 5-hour pool lasts 35 minutes on Go. On Go Plus it lasts 2.3 hours, and the $60 weekly pool lasts one such session plus change. Go Plus is 4x the pool for 4x the price, so the burn rate in hours does not improve.
2. **Cheap models are not the binding limit.** Three days of my real workload on DeepSeek costs $3.71, about 6% of the Go monthly pool. The monthly window still reads 59% because of one Kimi run and earlier GLM-5.3 days.
3. **Codex Free and Z.ai Lite throttled too.** Those lanes ran glm-5.4 and free models. Z.ai weekly is at 80% with 1.14x pace. An OpenCode upgrade does nothing for them, so the all-lanes-throttled picture is partly spread across plans.

## What may argue for Go Plus

- 30d pace is 5.47x, and the 30d window has 12 points less than 7d, so GLM-5.3 days before Dec 12 also weigh on it.
- At 30.95%/day the monthly window runs dry around Dec 24 unless pace drops.
- MiniMax M4 at 251k context costs $0.0155 a step, so 774 steps per $12 pool. At 354 steps/hour that is 2.2 hours on Go against 8.8 hours on Go Plus.

## Current routing and advice from the tool

- Configured editor daily driver: MiniMax M4 (`ocm`).
- Tool advice now: `ocd` (DeepSeek Flash), then `ocf` (free Flash); Z.ai glm-5.4 low for off-peak slices and vision.
- Subagents and overnight workers: DeepSeek Flash.

## Known flaws in my tool

- The benchmark models MiniMax with its own $15/month pool. If the pool is shared, those rows are wrong.
- Status shows the worst window, so an empty 5h window hides a healthy weekly and monthly position and the reverse.
- The Kimi guardrail fires after the fact on rolling 24-hour spend. It needs a rate trigger.
- The Kimi step count moved from 206 to 207 and cost from $11.97 to $12.01 between the two snapshots. Treat as 207 steps, $12.01.

## Ask

1. Confirm or refute from OpenCode's official pages: the Go and Go Plus 5h/weekly/monthly caps, whether they are one shared list-priced pool, and whether Go Plus scales 4x. Also verify current list prices for Kimi K3.1 Pro, MiniMax M4 and DeepSeek V4.1 Flash on Go. Cite URLs and the date read; mark anything missing as unverified.
2. Say what share of today's throttle each cause explains: the Kimi run, the GLM-5.3 days, the all-day DeepSeek and free usage, Z.ai and Codex usage.
3. One recommendation: stay on Go, Go Plus, or a different flat-rate plan beside Go. Exact C$/month including HST. State which model becomes the daily driver, at what context ceiling, and the expected steps per 5-hour session.
4. A routing rule per lane (interactive driver, subagents, overnight workers, vision) across Go, Codex Free and Z.ai Lite so that no window runs above 1x pace on a normal day, with a hard rule for when a 250k-context model may run.
5. A 7-day check with a cancel threshold, using numbers I can read off `ai-pace --json`.
6. If your earlier Go Plus recommendation still holds, say which single number in this doc would have to be wrong for it to fail.
