# Context Update for Gemini: Z.ai Lite (`glm-5.4`) Fails as a Daily Driver

Paste this into the Gemini thread that coordinated the **New Hybrid AI Pipeline** so we can re-route daytime interactive work and tighten the Z.ai Lite budget.

---

## Executive Summary

We implemented and live-tested your **New Hybrid AI Pipeline** today (Dec 13, 2026, Sunday = **0.5× off-peak** all day).

**Verdict: Z.ai Coding Plan Lite (`zai-coding-plan/glm-5.4`) is NOT viable as an interactive daily driver — even at 0.5× off-peak and `reasoningEffort: low`.**

- Hit **56% of the 5-hour cap in ~31 minutes** and **71% of the 5-hour cap in ~37–40 minutes** (crossing the 30% failover line in under 40 minutes).
- Burned **14% of the 7-day weekly cap in ~40 minutes** — nearly an entire day's even weekly budget (`14.3%/day`) in a single short work block.
- Switching to `glm-5.3` does **not** fix this: on Z.ai's credit schedule, **`glm-5.3` is 1.5× MORE expensive than `glm-5.4`**.

---

## Hard Telemetry (Z.ai API + `~/.local/share/opencode/opencode.db`)

### 1. Official Z.ai Lite Credit Math (`docs.z.ai/devpack/overview`)

- **Lite cap:** `2,000` credits / rolling 5h window, `10,000` credits / 7d week (Pro is 6×: `12,000 / 60,000`; Max is 14×: `28,000 / 140,000`).
- **Formula:** `credits = (input × M_in + cached_input × M_cache + output × M_out) / 10,000` (× `0.5` off-peak).

| Model | Input | Cached | Output | Same ~40m workload (off-peak) | Relative cost vs `glm-5.4` |
| --- | ---: | ---: | ---: | ---: | --- |
| `zai-coding-plan/glm-5.4` | 4.6 | 1.1 | 16 | ~1,296–1,420 cr (**65–71%** of 5h) | 1.0× |
| `zai-coding-plan/glm-5.3` | 6.9 | 1.7 | 24 | ~1,950+ cr (**~98%** of 5h) | **1.5× costlier** |
| `zai-coding-plan/glm-5.3-flash` | 1.15* | 0.28* | 4* | ~325 cr (**~16%** of 5h) | **4× cheaper** (2× after Dec 24) |

*\*Limited-time 50% promo Nov 24–Dec 24, 2026; normal rate is `2.3 / 0.56 / 8`.*

### 2. Measured Burn in ~40 Minutes (Dec 13, 5:17–5:54 PM EST, 0.5× Off-Peak Confirmed)

- **Z.ai API (`/api/monitor/usage/quota/limit` + `model-usage`):** `1,296` credits logged by 5:52 PM (`64%` used, `146` calls, `19.04M` tokens, `0` MCP calls), rising to **`71%` of 5h / `14%` of weekly** by 5:54 PM.
- **Off-peak 0.5× IS working:** at peak 1×, the exact same calls would have required `~2,600+` credits (>130% of the 5h cap).
- **85.2% of credit burn came from CACHED INPUT, not output or thinking:**
  - Cached input: **85.2%** (`1.1 / 10k` × `0.5` = `0.55` cr per 10k cached tokens)
  - Uncached input: **7.7%**
  - Output: **4.6%**
  - Reasoning: **2.4%** (pinning `reasoningEffort: low` barely dents total burn)
- **Why interactive coding kills Lite:**
  - OpenCode starts at `~19k` tokens on turn 1 (system prompt + skills + `AGENTS.md` + AXI ambient context).
  - Normal multi-turn interactive coding sessions quickly reach `115k–238k` context.
  - At `150k` cached context, **each tool call costs `8.25` credits** (`0.41%` of 5h cap). At `235k`, **each tool call costs `12.9` credits** (`0.65%` of 5h cap).
- **Per-session breakdown from `opencode.db`:**
  1. `ses_d8e8ade94ffebmGoIqfJVmArYI` (`Test message`): `76` turns, `167k` avg / `238k` max ctx, `13.2M` cached tokens → **`~844` cr (~42% of 5h cap)**.
  2. `ses_d8e75cca3ffeIXcdILhSGHV8lY` (`zai quota window UX`): `53` turns, `115k` avg / `155k` max ctx, `6.24M` cached tokens → **`~386` cr (~19% of 5h cap)**.
  3. Three short sessions (`8–10` turns each, `22k–53k` ctx): **`~93` cr combined (<5% of 5h cap)** — confirming that only short fresh-context slices fit Lite's 2,000-credit 5h ceiling.

### 3. Other Live Discrepancies Found During Implementation

1. **`glm-5.4` does NOT accept `medium` reasoning effort:** Z.ai API accepts `low`, `high`, or `max` only (`medium` returns an error). We pinned `low` in `opencode.json`, and even at `low`, cached input still burned 71% in 40m.
2. **Default `opencode.json` model drifted to Z.ai Lite:** `~/.config/opencode/opencode.json` currently has `"model": "zai-coding-plan/glm-5.4"`, routing every plain `oc` / `opencode` session into the 2,000-credit Lite bucket instead of `opencode-go/*`.
3. **Vision fallback correction:** `opencode-go/gemini-4-argon` server-side content filters reject personal résumé pages; it is excluded from the résumé vision chain in favor of `opencode/nemotron-3.5-super-vl-free` fallback.
4. **Full available model menu right now in OpenCode:**
   - **OpenCode Go:** `opencode-go/deepseek-v4.1-flash`, `opencode-go/deepseek-v4-pro`, `opencode-go/glm-5.4`, `opencode-go/glm-5.3`, `opencode-go/glm-5.3-flash`, `opencode-go/kimi-k3.1-pro`, `opencode-go/minimax-m4`, `opencode-go/qwen4-max`, `opencode-go/gemini-4-argon`, `opencode-go/claude-haiku-5-5`
   - **OpenCode Free ($0):** `opencode/deepseek-v4.1-flash-free`, `opencode/nemotron-3.5-super-vl-free`
   - **Z.ai Lite:** `zai-coding-plan/glm-5.4`, `zai-coding-plan/glm-5.3-flash`, `zai-coding-plan/glm-5.3`
   - **Claude Pro:** `Opus / Sonnet / Haiku 5.5` (5h currently 100% left; 7d 70% left)

---

## Revised Hybrid AI Pipeline (Updated for Real Z.ai Lite Limits)

> ### :zap: Revised Hybrid AI Pipeline (100% Flat-Rate · $0 API Bills)
>
> **Stack:** **OpenCode Go** (daily driver) + **Z.ai Coding Plan Lite** (strictly bounded short slices / escalation / vision — **NOT a daily driver**) + **Claude Pro** (`Opus / Sonnet / Haiku 5.5`)
>
> **Reality Check:** Z.ai Lite (`2,000` cr/5h, `10,000` cr/week) hits **50–71% of its 5-hr bar (and ~14% of its weekly bar) in ~35–40 minutes** of normal interactive `glm-5.4` coding — even during `0.5x` off-peak and at `low` effort — because cached input (`85%` of burn) costs `8–13` credits per tool call once a session reaches `150k–235k` context. `glm-5.3` is `1.5x` *worse*.
>
> **:sunny: Daytime Routing (`America/Toronto`)**
> - **Interactive Daily Driver (`oc` / default `opencode.json`):** `opencode-go/deepseek-v4.1-flash` (or another high-allowance `opencode-go/*` model for heavy interactive loops) + `$0` `opencode/deepseek-v4.1-flash-free` for `small_model` and `explore` subagents
> - **Long Multi-Turn Z.ai Alternative (if using Z.ai interactively):** `zai-coding-plan/glm-5.3-flash` (`4x` cheaper than `glm-5.4` through Dec 24 promo, `2x` cheaper after) — **never** `glm-5.3` (`1.5x` costlier)
> - **Targeted Escalation & UI/PNG Screenshots (`ocz`):** `zai-coding-plan/glm-5.4` (`low` default / `high` explicit — `medium` unsupported) **ONLY** for short, bounded sessions (`< 15` turns / `< 60k` context, compact or restart before `80k`) during `0.5x` off-peak (5 AM–1 AM EST M–F + all weekend)
> - **Architecture & Task Slicing:** Single-shot `Claude Opus 5.5` — **wrap by ~3:00 PM EST** so Claude's 5-hr bar resets to `0%` before night runs
>
> **:crescent_moon: Overnight Autonomous Pipeline (Fresh-Context Atomic Slices)**
> - **8:30 PM – 1:00 AM EST (+ Weekends):** Fresh `opencode run` per slice on `zai-coding-plan/glm-5.4` (`0.5x` off-peak) **strictly capped to short atomic slices (`< 15` turns, `< 60k` max context, ~20–50 cr/slice)** — résumé `.tex` tailoring, `pdflatex` + `pdfinfo` 1-page gates, and PNG vision audits; auto-failover to `opencode-go/deepseek-v4.1-flash` (`opencode/nemotron-3.5-super-vl-free` for résumé vision) at `<= 30%` Z.ai 5-hr or weekly remaining
> - **1:00 AM – 5:00 AM EST (M–F Z.ai 1x Peak):** Auto-switches to `opencode-go/deepseek-v4.1-flash` (and `opencode/nemotron-3.5-super-vl-free` for résumé vision; `gemini-4-argon` excluded for résumé PII content-filter refusals)
> - **Control Plane & Sign-Off:** `Claude Sonnet / Haiku 5.5` orchestrates worktrees, runs a `< 5k`-token final prose polish (`< 1%` Claude 5-hr burn/PR), and posts `**Firstmate · PR Ready**` to Discord
>
> **Core Rule:** Z.ai Lite is a **scalpel, not a daily driver**. Any session allowed to grow past `~80k` context on `zai-coding-plan/glm-5.4` will burn through half the 5-hour quota in 30–40 minutes. Every interactive long session stays on `opencode-go/*` (or `glm-5.3-flash`); Z.ai `glm-5.4` only runs fresh-context slices (`< 60k` ctx) or short targeted escalations.

---

## Questions for Gemini to Re-Coordinate

1. **Daily driver pick (`opencode.json` default + `oc`):** Given `opencode-go/*` also exposes `deepseek-v4.1-flash`, `deepseek-v4-pro`, `glm-5.4`, `kimi-k3.1-pro`, `minimax-m4`, and `qwen4-max`, which model should replace `zai-coding-plan/glm-5.4` as my interactive daily driver (and how should we guard OpenCode Go's quota)?
2. **Z.ai Lite budget split:** With only `2,000` credits/5h and `10,000`/week (~`1,428` cr/day even pace), should we:
   - Reserve **100% of Z.ai Lite** for short overnight atomic slices + PNG vision (and zero daytime interactive sessions), OR
   - Route daytime `ocz` to `zai-coding-plan/glm-5.3-flash` (`4×` cheaper through Dec 24) and keep `glm-5.4` strictly for `fm-resume-e2e` / escalation?
3. **Hard guardrails to add in config/scripts:** Should we add a max-context/turn warning or automatic `zai-quota` pre-flight check in `fm-model-router` (failing over automatically when 5h `<= 30%` or daily pace `< 10%/d`) instead of manual policy only?
