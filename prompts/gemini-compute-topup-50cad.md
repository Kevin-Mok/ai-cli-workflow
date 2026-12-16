# Task: best way to spend up to C$50/month on more AI coding compute

Today is 2026-12-14, Toronto. Research current offers on the web and recommend what to buy, if anything. Research only.

## Constraints
- At most C$50/month of NEW spend, all-in (convert USD at today's rate, add 13% Ontario HST where charged).
- Flat-rate or hard-capped prepaid only. No uncapped pay-as-you-go.
- Must work from a Linux terminal: OpenCode first, then Claude Code orchestration ("Firstmate") with overnight headless workers. State clearly when a plan is locked to its vendor's own client.

## Current paid stack
- Claude Pro (about C$28/mo): planning and coordinator.
- OpenCode Go (US$10/mo, activated about Dec 13): editor and workers.
- Z.ai GLM Coding Plan Lite (US$18/mo): vision and short slices.
- Codex Free: backup.

## Quota snapshot, Dec 14 15:05 EST
| Lane | Left | Resets | Pace vs even spend |
|---|---|---|---|
| Claude Pro 5h / 7d | 98% / 70% | 2h / 3d | slow |
| Claude extra usage | US$5.71 of $20 spent | | |
| Z.ai Lite 5h / 7d | 98% / 85% | 2h / 6d | on pace (my tool still flags throttle) |
| OpenCode Go 5h / 7d / 30d | 87% / 95% / 79% | 2h / 6d / 29d | 30d window 3.2x fast (19.8%/day vs 2.73%) |
| Codex Free 30d | 80% | 28d | 2.8x fast |

## Measured OpenCode usage (only 3 active days, weekend-heavy; do not treat as steady state)
73 sessions, 271 prompts, 2.1k steps, 260.8M tokens: cached input 251.8M (97.2% of input), uncached 7.2M, output 0.68M, reasoning 1.2M.
| Model | Tokens | Steps |
|---|---|---|
| opencode-go/deepseek-v4.1-flash | 96.8M | 802 |
| opencode-go/glm-5.3 | 127.6M | 965 |
| zai-coding-plan/glm-5.4 | 23.1M | 217 |
| opencode/deepseek-v4.1-flash-free | 12.5M | 117 |
| others | <1M | |
Claude Code token usage is NOT included.

Earlier measurement: Z.ai Lite glm-5.4 used 71% of its 5h cap and 14% of its week in about 40 minutes of interactive coding; 85% of the burn was cached input, with sessions growing to 115k-238k context.

My impression, unverified: Claude gives the least usage per dollar, then Z.ai, then OpenCode Go. Confirm or refute it with numbers.

## Research
1. From official pricing and limits pages, get today's price, quota unit, 5h/weekly/monthly caps, per-model rates (especially cached input), third-party-client permission, and promo expiry for: a second or higher OpenCode tier (is there one, and is a second account allowed?), OpenCode Zen credits, Z.ai Pro and annual billing, Google AI Pro / Antigravity, ChatGPT Plus (Codex), Claude Max or extra usage, Grok / Cursor plans, and any other credible flat-rate coding plan you find (e.g. Kimi, MiniMax, Qwen, Chutes, Synthetic, GitHub Copilot).
2. Replay my token mix against each plan's caps and compute how many such 3-day workloads fit in a month, and usable tokens per C$. Show the arithmetic. Where a vendor hides its limits, say so, use dated user reports, and label it an estimate.
3. Compare against spending nothing: smaller contexts (fresh sessions under 60k), cheaper models inside plans I already pay for, moving glm-5.3 work to a cheaper model. Estimate the savings from the same data.
4. Consider replacing a current plan (for example dropping Z.ai) and putting that money plus the C$50 elsewhere; report it as a separate option.

## Output
1. One recommendation: what to buy, exact C$/month, expected capacity gain, and what to route to it.
2. Comparison table of every candidate: all-in C$, caps, usable tokens per C$, works in OpenCode (yes/no), evidence quality.
3. Rejected options, one line each.
4. A 7-day check I can run to confirm the choice, with a threshold for cancelling.
5. Every price and limit cites a URL and the date you read it. Anything you could not verify is marked "unverified"; never fill a gap from memory.
