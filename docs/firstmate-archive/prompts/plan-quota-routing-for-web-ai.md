# Quota routing and token-savings review

Act as a pragmatic usage planner for a single developer's AI coding stack. Recommend how to allocate work across the plans below to get maximum useful coding output without hitting rolling limits, weekly limits, or unexpected overage. Use the live stats, pricing assumptions, workflow costs, and questions below. Separate verified facts from assumptions and flag what data is missing.

## Date and timezone

- Current time: Monday 2026-12-14 12:16 EST (17:16 UTC).
- Timezone for plan rules: America/Toronto.
- Weekly Z.ai reset: 2026-12-20 21:00 UTC.
- Claude weekly reset: 2026-12-17 22:59 UTC.
- Claude 5-hour reset: 2026-12-14 21:59 UTC.

## Current observed usage

From live `quota-axi --json` at 2026-12-14T17:16:07Z. `quota-axi` is upgraded to 0.1.74 and the OpenCode Go credential is now readable from the legacy `auth.json` bridge, so all five main providers below are live/fresh:

- **Claude Pro**: 5-hour window 100% remaining (resets 2026-12-14 21:59 UTC); weekly 70% remaining (resets 2026-12-17 22:59 UTC); extra usage $5.71 spent of $20 limit (71% remaining). Effective remaining 70% (weekly-bound). Pace behind; burn multiple 0.56. Spend priority 0.9576.
- **Z.ai GLM Coding Plan Lite**: 5-hour window 100% remaining (cycle metadata missing); weekly 86% remaining, resets 2026-12-20 21:00 UTC. Effective remaining 86% (weekly-bound). Pace ahead; burn multiple 1.16; projected exhaustion 2026-12-19 21:44 UTC at current burn. Spend priority -0.1827.
- **OpenCode Go**: 5-hour rolling window 0% used / 100% remaining (resets 2026-12-14 22:07 UTC); weekly 0% used / 100% remaining (resets 2026-12-21 00:00 UTC); monthly **19% used / 81% remaining**, cycle started 2026-12-12 18:36 UTC and resets 2027-01-12 18:36 UTC. Effective remaining 81% (monthly-bound). Monthly pace ahead; burn multiple 3.03; projected exhaustion 2026-12-23 00:10 UTC if current rate continues (early confidence). Spend priority -1.5472. Plan caps: $12 rolling 5 hours, $30 weekly, $60 monthly.
- **OpenCode Zen free models**: available in OpenCode model list; no tracked quota. Separate from OpenCode Go subscription allowance.
- **Codex free**: 80% remaining in a 720-hour window, 62,500 credits remaining, resets 2027-01-11 16:14 UTC; projected exhaustion 2026-12-22 21:21 UTC if current burn continues (early confidence). Pace ahead; burn multiple 2.94. Spend priority -2.0791.
- **Cursor Free**: 100% remaining; resets 2026-12-16 20:43 UTC. Effective remaining 100%; spend priority 3.2653.
- **Other providers**: OpenAI, DeepSeek direct API, OpenRouter, Grok, Kimi, Copilot, etc. are not configured in local quota tracker (`auth_required`/unavailable).

## Stack and plan rules

### Z.ai GLM Coding Plan Lite

- Models available: `zai-coding-plan/glm-5.4` (1M context, native PNG vision), `zai-coding-plan/glm-5.3`, `zai-coding-plan/glm-5.3-flash`.
- Allowance: 2,000 credits per rolling 5-hour window; 10,000 credits per week.
- Toronto off-peak 0.5x multiplier: 5:00 AM-1:00 AM EST Mon-Fri plus all weekend (Fri 5:00 AM EST through Mon 1:00 AM EST). Peak 1x: 1:00 AM-5:00 AM EST Mon-Fri. Summer EDT shifts one hour later (off-peak 6:00 AM-2:00 AM, peak 2:00 AM-6:00 AM).
- Pin `glm-5.4` reasoning effort to `low` (routine edits/LaTeX) or `high` (multi-file code/vision); never let it default to max thinking.
- Do not run long auto-compacting sessions. Use fresh sessions and atomic slices under roughly 50k-60k total context.
- Z.ai is intended for bounded feature slices and reviews, not long exploratory rabbit holes.

### Claude Pro

- Models: Opus 5.5, Sonnet 5.5, Haiku 5.5.
- Current working pattern: daytime architecture/slicing via single-shot `claude --model opus --effort high -p`, 1-3 turns max, hard stop around 3:00 PM EST so the rolling clock resets before evening work.
- Overnight control plane: Sonnet 5.5 / Haiku 5.5 (`low`) orchestrating worktrees under 50k context, browser/DOM checks, and optional stateless Sonnet prose polish under 5k tokens.
- Do not use Opus as the general coordinator. Avoid leaking usage from background services.

### OpenCode Go (`opencode-go/*`)

- Paid subscription plan; user reports 19% monthly usage.
- Available models include:
  - `opencode-go/deepseek-v4.1-flash` (current session model; display name DeepSeek V4.1 Flash 1214)
  - `opencode-go/deepseek-v4-pro`
  - `opencode-go/glm-5.3`, `opencode-go/glm-5.3-flash`, `opencode-go/glm-5.4`
  - `opencode-go/gemini-4-argon` (vision backup)
  - `opencode-go/claude-haiku-5-5`
- Intended default for quick single-file edits, shell scripts, and OpenCode explore/search subagents.
- Automatic failover from Z.ai when its 5-hour or weekly bar exceeds roughly 70% or pauses.
- Free OpenCode models also appear in the model list:
  - `opencode/deepseek-v4.1-flash-free`
  - `opencode/nemotron-3.5-lightning-free`
  - `opencode/nemotron-3.5-super-vl-free`
- Clarify in your answer: the free `opencode/deepseek-v4.1-flash-free` model is separate from the paid `opencode-go/deepseek-v4.1-flash` allowance and separate from a direct DeepSeek API key. Direct DeepSeek API is not configured in the local quota tracker.

### Night/day pattern

- Day: multi-file coding and UI fixes on Z.ai `glm-5.4`; `/new` between tasks.
- Quick edits/search: OpenCode Go DeepSeek Flash or free OpenCode DeepSeek Flash.
- Planning: single-shot Claude Opus before ~3:00 PM EST.
- Evening kickoff around 8:30 PM EST: dispatch worktrees; overnight control plane on Claude Sonnet/Haiku.
- Overnight weekday off-peak 8:30 PM-1:00 AM EST and weekends: fresh Z.ai `glm-5.4` slice per run.
- Overnight weekday peak 1:00 AM-5:00 AM EST: OpenCode Go DeepSeek Flash for text, plus Gemini/Nemotron for PNG vision.
- Avoid long-running sessions over 150k tokens; split into fresh runs with one outcome and a 1-4 file boundary each.

## Z.ai cost model already calculated

Simulation assumptions: first turn bills base context at full input rate; later turns bill new per-turn input at full input rate and prior full context at cache rate; output billed per turn; all turns assumed off-peak 0.5x; per 10k tokens. Rates used:

- `glm-5.4`: input 4.6, cache 1.1, output 16.0 credits per 10k tokens.
- `glm-5.3-flash` promo: input 1.15, cache 0.28, output 4.0.
- `glm-5.3-flash` normal: input 2.3, cache 0.56, output 8.0.

Results at off-peak:

| Workflow | Simulation | Credits | Runs/day at 1,428 cr/day |
|---|---|---:|---:|
| A: 15-turn focused `glm-5.4` feature slice, base 19k, +2k/turn, 600 out/turn, ends ~58k ctx | 15 turns | 47.7 | 30.0 |
| B: 20-turn `glm-5.3-flash` session, base 19k, +2k/turn, 600 out/turn, ends ~71k ctx | 20 turns, promo | 17.6 | 80.9 |
| B normal post-Dec-24 | 20 turns, normal rate | 35.3 | 40.5 |
| C: one-shot 45k-input audit, 4k output, `glm-5.4` | 1 turn | 13.6 | 105.4 |
| D: full 3-slice resume PR on `glm-5.4`: 2 turns from 12k, 3 turns from 18k, 1 turn from 16k | 6 turns total | 21.6 | 66.0 |

Daily budget target = 10,000 weekly credits / 7 = ~1,428 credits/day. Rolling 5-hour cap = 2,000 credits. Model does not include reasoning tokens, image tokens, cache misses, or exact peak-hour mixing, so these costs are lower bounds. `glm-5.3-flash` promo ends Dec 24, 2026.

## Questions to answer

1. **Plan allocation**: Given current usage (Claude weekly 70% remaining with 3 days left, Z.ai weekly 86% remaining, OpenCode Go 19% monthly used, Codex free 80% remaining, Cursor free 100%), what is the best min-max routing policy for the next 7 days? Include concrete thresholds for switching providers, daily caps, weekly pacing, and which task types go to which model/plan. Consider that OpenCode Go is already 19% monthly and should not be treated as unlimited.
2. **Daily driver**: Is `opencode-go/deepseek-v4.1-flash` (DeepSeek V4.1 Flash 1214) a sound daily driver for quick edits and search, and should the free `opencode/deepseek-v4.1-flash-free` replace it where possible? Explain quota, reliability, privacy/training, rate-limit, and fallback tradeoffs. Distinguish Go subscription from OpenCode Zen free tier and from a direct DeepSeek API key.
3. **Z.ai vs Claude vs OpenCode split**: Recommend a weekly schedule that uses Z.ai off-peak 0.5x capacity, preserves Claude for high-value architecture/review while avoiding early 5-hour exhaustion, and uses OpenCode Go/Free for the rest. Account for realistic human time, not just theoretical daily caps.
4. **Guardrails**: Give a short checklist for avoiding quota walls and accidental long-context burn. Include what to monitor and when to use a fresh session.
5. **iii.dev evaluation**: Evaluate https://iii.dev/ specifically for whether adopting it would save tokens or money for this workflow. It describes itself as an engine/runtime that connects functions, agents, APIs, models, browsers, and machines via workers, with a harness and worker registry, and claims live discovery keeps context small. Assess realistically:
   - Does it reduce LLM tokens by changing what context/tools are sent, or is it primarily infrastructure/orchestration?
   - How would it fit alongside OpenCode, Z.ai, Claude Code, and Firstmate worktrees? Would it replace the agent harness, wrap it, or run alongside it?
   - What are actual token/cost savings mechanisms (tool/schema context reduction, function discovery, caching, routing, tracing) versus vendor claims and benchmarks? Flag vendor bias and missing evidence.
   - Evaluate setup, operational, security, lock-in, maintenance, and failure-mode costs for one developer.
   - List any specific tests or benchmarks to run before adopting it, and give a clear recommendation: adopt now, pilot narrowly, monitor, or reject for now.

Return: (a) a concise recommended weekly allocation table, (b) routing rules by task/time/plan, (c) answers on DeepSeek and free tier, (d) guardrails, and (e) an explicit iii.dev verdict with reasoning and next steps.
