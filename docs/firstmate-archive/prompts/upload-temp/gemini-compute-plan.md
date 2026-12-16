# Which compute should I add? Budget: C$50/month after 13% Ontario HST (2026-12-13)

## Current paid stack

- Claude Pro (C$28/mo): coordinator, Sonnet 5.5.
- OpenCode Go (US$10/mo): workers, GLM-5.3.
- Gemini and Anthropic API credit: read-only planning and review.
- No OpenAI models.

## Measured usage (one real work day, Dec 12, plus a little on Dec 13)

Correction: the OpenCode total below is almost all Dec 12. Dec 12 = about US$29, or 14% of the GLM-5.3 month and 29% of its weekly limit in ONE day. At that rate the week limit is hit on day 4 and the month on day 7. About 80% of the largest sessions' volume was long interactive desktop chores in one dotfiles repo, not job work. Claude on Dec 12 was mostly Opus (about 78M cache read), since switched to Sonnet.

OpenCode (`opencode stats --days 2 --models --cost`, all Go, almost all GLM-5.3):
- Input 1.3M, output 218K, reasoning 618K, cache read 100.3M (98.7% cached).
- My estimate at Go token prices: about US$32 of GLM-5.3's US$200 monthly allowance, about 16% of a month.
- One revision job today: about 7.3M tokens, roughly US$2-3 (inferred from the model label, not isolated).
- The dashboard percentages were NOT readable locally.

Claude Pro (quota meter, 2026-12-13 about 18:30 UTC):
- 5-hour window: 32% left, projected to run out before reset.
- 7-day window: 73% left, about 2.8 days into the window.
- Today's transcripts by model (calls / cache read / output): Sonnet 158 / 19.4M / 157K; Opus 102 / 10.8M / 72K; Haiku 43 / 8.5M / 41K.
- Cause of most volume: long sessions rereading their history.

## User-visible pain

The Claude limit forced downgrades from Opus to Sonnet to Haiku. This is unacceptable: quality matters. Any plan must say how to keep a strong coordinator model for a full work day.

## Changes already made

Opus review loop removed, reviews moved to Gemini API (2 rounds max), workers at low effort, unattended refills disabled, startup preferences cut 72%.

## Checked against OpenCode's docs and model API (2026-12-13)

- Go US$10, Go Plus US$40. 5-hour limit = 20% of monthly allowance, weekly = 50%.
- Allowances are NOT separate pools: each model's usage is a fraction of one shared plan allowance.
- Monthly allowance per model, Go -> Go Plus (US$):
  GLM-5.3 200 -> 400; DeepSeek V4.1 Flash 100 -> 200; GLM-5.3-Flash 60 -> 180; GLM-5.4 15 -> 60; DeepSeek V4 Pro 15 -> 60; Claude Haiku 5.5 15 -> 60; Gemini 4 Argon 15 -> 60.
- Price per 1M tokens (input / cache read / output): GLM-5.3 and GLM-5.4 1.40 / 0.26 / 4.40; GLM-5.3-Flash 0.15 / 0.03 / 0.50; DeepSeek V4.1 Flash 0.15 / 0.003 / 0.60 (2x in some weekday hours).

## Problems with your previous plan

1. Switching workers to GLM-5.4 is wrong: same token price as GLM-5.3 but US$60 allowance on Go Plus against US$400, about 6.7x less.
2. The upgrade only adds worker compute. The limit under pressure is Claude's 5-hour window, which it does not touch.
3. "Claude under about 12%/day" has no measured basis.
4. Z.ai and MiniMax plan figures: not verified by me. Cite their official pages.

## Decide

0. Would DeepSeek V4.1 Flash for chores (same tokens: about 1% of its allowance instead of 16%) with GLM-5.3 only for job work remove the need to buy?
1. Buy now, or measure one normal week first? State the threshold that triggers a purchase.
2. If buying, which single option under C$50 helps the real bottleneck?
3. Can any option move coordinator work off Claude Pro without OpenAI models, and at what quality risk?

## Reply format (so it can be checked locally)

Return exactly one JSON block, then at most 10 lines of reasoning. No shell commands.

{
  "recommendation": "buy|wait",
  "option": "name or null",
  "monthly_cost_cad_incl_hst": 0,
  "fx_rate_used": 0,
  "bottleneck_it_fixes": "claude_5h|claude_7d|opencode|none",
  "trigger_to_buy": "a number read from a named meter",
  "default_worker_model": "opencode-go/...",
  "claims": [{"claim": "", "source_url": "", "number": 0}],
  "assumptions": [""],
  "what_would_change_my_mind": [""]
}
