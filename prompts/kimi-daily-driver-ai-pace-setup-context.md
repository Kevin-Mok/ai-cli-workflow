# Context: Kimi K3.1 Pro daily driver + Go ($10) vs Go Plus ($40) benchmark in `ai-pace` (2026-12-14)

Use this setup context to review/advise on model routing and OpenCode Go pacing. Do not change files; reply with recommendations.

## Current setup

- Interactive daily driver (`oc`): `opencode-go/kimi-k3.1-pro`.
- `~/.config/opencode/opencode.json` (and `~/linux-config/dot_config/opencode/opencode.json`):
  - `model`: `opencode-go/kimi-k3.1-pro`
  - `small_model`: `opencode/deepseek-v4.1-flash-free`
  - `agents.general.model`: `opencode-go/deepseek-v4.1-flash`
  - `agents.explore.model`: `opencode/deepseek-v4.1-flash-free`
  - `provider.zai-coding-plan.models.glm-5.4.options.reasoningEffort`: `low`
- Fish abbreviations (`~/.config/fish/config.fish`; source `dot_config/fish/config.fish.tmpl`):
  - `oc` = `opencode` (Kimi daily driver)
  - `ocf` = `opencode --model opencode/deepseek-v4.1-flash-free` ($0 overflow / quick single-file edits)
  - `ocm` = `opencode --model opencode-go/minimax-m4` (co-driver / backup; $15 Go -> $60 Go Plus, 4x scale)
  - `ocp` = `opencode --model opencode-go/deepseek-v4-pro` (text-only second-opinion escalation)
  - `ocz` = `opencode --model zai-coding-plan/glm-5.4 --variant low` (off-peak <15 turn / <50k ctx slice / vision)
  - `pace` = `ai-pace` (live pacing + Kimi Go vs Go Plus benchmark)
- `fm-model-router` still routes overnight/automated text and LaTeX workers to `opencode-go/deepseek-v4.1-flash` or `zai-coding-plan/glm-5.4` (`low`, off-peak <15 turns), and now explicitly filters out `opencode-go/kimi-k3.1-pro` from Firstmate picks. Kimi is interactive daytime + on-demand PNG vision/audits only.

## `ai-pace` Kimi benchmark module

Added hardcoded reference table and live telemetry/replay:

- Kimi rates (`opencode-go/kimi-k3.1-pro`): $2.00/1M uncached input, $0.20/1M cached input, $10.00/1M output.
- Go (US$10/mo ≈ C$16.30 at 1.4425 FX + 13% HST):
  - Monthly Kimi pool: $60 (est. ~588 req/mo)
  - Weekly cap (50%, resets Mon 00:00 UTC): $30 (~294 req/wk)
  - 5-hour rolling cap (20%): $12 (~158 req/5h)
  - Sustainable daily ceiling: $2.00/day (3.33%/day of monthly pool)
- Go Plus (US$40/mo ≈ C$65.20; +C$48.90/mo upgrade):
  - Monthly Kimi pool: $120 (~1,180 req/mo)
  - Weekly cap (50%): $60 (~590 req/wk)
  - 5-hour rolling cap (20%): $24 (~318 req/5h)
  - Sustainable daily ceiling: $4.00/day
- Reads live 5h/7d/30d remaining % from `quota-axi --json` and read-only `~/.local/share/opencode/opencode.db` for actual last-3-day and last-24-hour token mix (uncached input, cached input, output + reasoning, steps) and actual Kimi spend so far.
- Displays side-by-side Go vs Go Plus:
  - Remaining dollar and token headroom per 5h/7d/30d window.
  - Session capacity left now for 15-turn slices (~58k end ctx, ~$0.29), 25-turn interactive (~84k, ~$0.53), 50-turn marathons (~149k, ~$1.36).
  - Historical 3-day workload replay per month: 100% Kimi vs hybrid (Kimi daytime + DeepSeek V4.1 Flash overnight), plus usable M tokens per CAD.
  - Guardrail: triggers if 30d daily burn > 3.3%/day ($2.00/day Go or $4.00/day Go Plus) or 5h remaining < 25%; advises switching `oc` to `opencode-go/minimax-m4` (4x $60/mo pool on Go Plus) or `opencode-go/deepseek-v4.1-flash` ($100/$200 pool) / `opencode/deepseek-v4.1-flash-free`.
- Interfaces: compact section auto-printed by `ai-pace`; detailed via `ai-pace --kimi-bench`; structured under `.kimi_bench` in `ai-pace --json`.

## Latest live verification (2026-12-14 ~16:13 EST)

- Quota remaining: 5h 86%, 7d 95%, 30d 79%.
- 3-day workload: 2,178 steps / 273.58M tokens (7.49M uncached in, 264.19M cached in, 1.90M out+reasoning) = $86.81 if all Kimi.
- 24h workload: 1,191 steps / 160.89M tokens.
- Actual `opencode-go/kimi-k3.1-pro` spend so far: $0.04 (1 step, 0.02M tokens).
- Go: 5h $10.32 / 32.5M tok / 35, 19, 7 sessions; 7d $28.50 / 89.8M / 98, 53, 20; 30d $47.40 / 149.4M / 163, 89, 34.
- Go Plus: 5h $20.64 / 65.0M / 71, 38, 15; 7d $57.00 / 179.6M / 196, 107, 41; 30d $94.80 / 298.8M / 326, 178, 69.
- Replay/mo: Go 6.91x Kimi / 6.91x Hybrid; 11.6/11.6 M tok/C$. Go Plus 13.82x / 13.82x; 5.8/5.8 M tok/C$. (Hybrid equals 100% Kimi here because actual 3-day data had no Toronto overnight tokens.)
- Guardrail currently triggered: 30d daily burn 18.9%/day (new monthly cycle, low elapsed days) > 3.3%/day; advice shown to switch `oc` to MiniMax M4 / DeepSeek V4.1 Flash / free Flash.
- `opencode run -m opencode-go/kimi-k3.1-pro "Reply with OK and your model ID."` returned `OK — kimi-k3.1-pro`.
- `python3 -m unittest tests.test_ai_pace_lanes -v`: 7/7 pass.

## Ask

Review this allocation: is Kimi the right interactive daily driver for the observed ~$86.81/3d token mix on Go ($10), or should I upgrade to Go Plus ($40) or move more daytime work to DeepSeek V4.1 Flash / MiniMax M4? Also flag any flaw in the benchmark assumptions or guardrail thresholds.
