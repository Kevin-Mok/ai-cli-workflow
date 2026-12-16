# Diagnostic: Kimi K3.1 Pro burned the OpenCode Go 5h window in 35 minutes

Paste this to Gemini. It explains what burned the OpenCode Go quota on 2026-12-14, shows the arithmetic, and asks for one recommendation on the next daily-driver step that fits a C$50/month ceiling, allows a 5-hour straight session, and keeps the weekly and monthly windows in check. All numbers below are measured from my local logs unless marked unverified. Research current prices on the web; do not fill gaps from memory.

## Question

What is my next best step if I want to upgrade my interactive daily driver, without going over C$50/month, while being able to code for 5 hours straight and keeping the weekly and monthly windows in check?

Budget reading: I already pay for Claude Pro, OpenCode Go and Z.ai Lite (about C$73.64/month total). Treat C$50 as the ceiling on NEW monthly spend, all-in (USD converted at today's rate plus 13% Ontario HST). Also show, as a separate option, spending that replaces Z.ai Lite. Flat-rate or hard-capped plans only. Must work from a Linux terminal through OpenCode.

## What happened (2026-12-14, Toronto time)

| Time | Go 5h left | Go 7d left | Go 30d left | What ran |
|---|---|---|---|---|
| 15:05 | 87% | 95% | 79% | DeepSeek V4.1 Flash workers |
| 16:13 | 86% | 95% | 79% | 1 Kimi probe step |
| 17:10-17:49 | -> 0% | -> 55% | -> 59% | 206 Kimi K3.1 Pro steps |

Kimi run, measured from `~/.local/share/opencode/opencode.db`:

- 206 steps in about 35 minutes (5.9 steps/minute), one continuous block from 17:10 to 17:49.
- 50.6M tokens: 0.49M uncached input, 50.0M cached input, 0.10M output + reasoning. 98.8% of tokens were cache reads.
- Median context per step 251k, 90th percentile 338k, max 349k.
- List-price cost: $11.97. The window lost 40 points of the weekly pool and 20 points of the monthly pool in the same interval. DeepSeek added under $1 in that interval.
- Burn rate: about $20/hour. The 5-hour window held about $12, so it lasted 35 minutes.

So yes, switching to Kimi cooked the window. The cause is context size times Kimi's cache-read price, not the number of requests.

## Cost per step at the observed mix (2.4k uncached in, 242k cached in, 490 out)

Rates are USD per 1M tokens: Kimi $2.00 / $0.20 cached / $10.00 out. MiniMax M4 $0.80 / $0.05 / $3.10. DeepSeek V4.1 Flash $0.15 / $0.003 / $0.60. MiniMax and DeepSeek rates come from my benchmark constants and are unverified against the vendor page today.

| Model | 251k context | 60k context | Steps per $12 5-hour pool at 251k | at 60k |
|---|---|---|---|---|
| Kimi K3.1 Pro | $0.0580 | $0.0212 | 207 | 566 |
| MiniMax M4 | $0.0155 | $0.0063 | 774 | 1,900 |
| DeepSeek V4.1 Flash | $0.0014 | $0.0008 | 8,760 | 14,600 |

The 207 Kimi steps took the 5h window from 86% to 8%, which matches the $12 pool row. At Kimi's observed pace of 354 steps/hour, MiniMax lasts about 2.2 hours in one 5-hour pool at 251k context, and about 5.4 hours at 60k context.

## Pool hypothesis (fits the data, not vendor-confirmed)

The Go pool looks like one shared pool priced at list-rate USD: $60/month, $30/week (50%), $12 per 5 hours (20%). Evidence: $11.97 of Kimi plus under $1 of DeepSeek moved the weekly window by 40 points ($12 of $30) and the monthly by 20 points ($12 of $60). Two ratios, one consistent pool size.

Earlier support, weaker: on Dec 12-14, GLM-5.3 (964 steps, 127.7M tokens) plus DeepSeek ($1.16) moved the monthly window 21 points, about $12.60. That implies GLM-5.3 costs roughly $0.09 per 1M blended. Unverified.

Alternative I cannot rule out: pools are per model (Kimi $60/month, MiniMax $15/month). This event cannot separate the two because only Kimi was burning. The difference matters: under a shared pool MiniMax gets the full $12 per 5 hours; under per-model pools it gets $3.

## What this means for the three goals

1. **5 hours straight.** The window is 20% of the monthly pool, and the week is 50%, so Go allows 2.5 full 5-hour windows per week whatever the model. A 5-hour session at a heavy 100 steps/hour is 500 steps. On Go that costs about $29 on Kimi, $7.75 on MiniMax M4, $0.70 on DeepSeek Flash at 251k context. Only MiniMax at 60k context ($3.15) or DeepSeek fits with room.
2. **Weekly in check.** $30/week. MiniMax at 251k context: 3.9 such sessions a week.
3. **Monthly in check.** $60/month is the binding limit at $2/day. MiniMax at 251k: 7.7 sessions a month (1.8 a week). MiniMax at 60k: 21 sessions a month. Kimi at 60k: 5.7 sessions a month at $10.60 each, with nothing left for anything else.

My 3-day workload replayed for a month on Go: 100% Kimi 0.60x, 100% MiniMax 2.1x, 30% MiniMax + 70% DeepSeek 5.47x. A month needs 10x. The 3 days were weekend-heavy, so treat that as a high estimate.

## Remaining quota now (18:09 EST)

- 5h: 0%, resets 22:18 EST tonight.
- 7d: 55% (about $16.50 under the shared-pool hypothesis), resets Mon Dec 21 00:00 UTC.
- 30d: 59% (about $35.40), resets Jan 12.
- At the weekend hybrid pace ($3.69/day) the monthly window runs dry around Dec 24. At the Go even-pace of $2/day it lasts to the reset.
- I am currently working on Z.ai glm-5.4 instead (5h 99%, 7d 85%).

## Known flaws in my benchmark (`ai-pace --model-bench`)

- It models MiniMax with its own $15/month Go pool. If the pool is shared, those rows are wrong and should use $60.
- Its Kimi guardrail fires on rolling 24-hour spend over $2/day. That is after the fact: the window was at 8% before it could help. It needs a rate trigger (for example, 10-minute burn above 5% of the 5-hour pool).
- Session-cost estimates (15/25/50-turn) assume far smaller contexts than the 251k median I actually ran.
- At 17:47 the dashboard's top Critical alert showed a cycle-burn line (34.1%/day) left over from the GLM-5.3 days. It is not caused by today's Kimi spend and should not be Critical.

## Ask

1. Confirm or refute the shared list-price pool from OpenCode's official pricing and limits pages for Go and Go Plus. State the 5h/weekly/monthly caps for Go Plus and whether they scale 4x. Cite URLs and the date read; mark anything missing as unverified.
2. One recommendation with exact C$/month, what to route to it, and the expected steps per 5-hour session. Cover at least: stay on Go with MiniMax M4 and 60k contexts; Go Plus (C$65.20 new, or +C$35.86 net if I drop Z.ai Lite); a second flat-rate plan of at most C$33.70 beside Go for the driver only (price Kimi, MiniMax, Z.ai Pro and any other credible terminal-friendly plan you find).
3. A routing rule per lane (interactive driver, subagents, overnight workers, vision) that keeps the monthly window under $2/day on Go.
4. A 7-day check with a cancel threshold.
5. A one-line test I can run to prove the pool hypothesis: a fixed MiniMax step count whose quota delta differs between shared and per-model pools. Give the expected delta under each.
