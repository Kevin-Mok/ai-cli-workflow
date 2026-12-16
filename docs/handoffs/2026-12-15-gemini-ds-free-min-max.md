# Handoff: DeepSeek free-plan min-max and daily driver (DeepSeek V4.1 Flash 1214)

Written: 2026-12-15 17:29 EST.
Every claim below was true at write time. State may have moved on. Check branches, PRs, quotas and model lists before acting.

## Goal for next session

Research and propose (no edits yet) how to min-max the free DeepSeek tier and pick the best daily driver after the DeepSeek V4.1 Flash 1214 release. Ground it in the whole linux-config and Firstmate setup.

Deliver:
1. Recommended daily driver.
2. Routing rules (when to use free, Go, Z.ai GLM-5.4, Claude).
3. Config diffs as proposals only. No edits to repo files in this pass.

## Known facts (at write time)

- `opencode/deepseek-v4.1-flash-free` is the $0 model. OpenCode Zen models endpoint names it "DeepSeek V4.1 Flash 1214 Free" (release 2026-12-14). Docs say free is "for a limited time", no end date.
- `opencode-go/deepseek-v4.1-flash` is the paid-plan model, named "DeepSeek V4.1 Flash 1214". At write time its 5h window was at 100%.
- Z.ai GLM-5.4: off-peak only per routing rules.
- Current config default: `dot_config/opencode/opencode.json` sets `model` and `general` agent to `opencode-go/deepseek-v4.1-flash`; `small_model` and `explore` use the free model. Not yet changed.
- Routing doc: `plans/flat-rate-model-stack-routing.md`. Existing rule: use free Flash when Go monthly is low or burn is high.

## Sources to read

- `dot_config/opencode/opencode.json`
- `dot_claude/CLAUDE.md.tmpl`
- `dot_config/fish/config.fish.tmpl` (abbrs `oc`, `ocd`, `ocf`)
- `plans/flat-rate-model-stack-routing.md`
- `plans/zai-quota-ux.md`
- `docs/handoffs/2026-12-14-ai-pace-sync.md`
- `scripts/fm-model-router`
- `tests/test_ai_pace_lanes.py`
- Live: https://opencode.ai/docs/zen and https://opencode.ai/zen/v1/models (verify 1214 limits and pricing)
- Uncommitted work in tree (do not stage): statusline quota files, privacy gate files, `prompts/gemini-*`.

## Constraints

- Proposals only. Do not edit config or push.
- Repo rule: tests before behavior changes; any future config change must update tests such as `tests/test_ai_pace_lanes.py`.
- Do not include personal data in external requests.

## Suggested skills

- `context-handoff` for multi-session continuation.
- `mattpocock-skills:research` for source-backed research on 1214 limits.
- `ai-workflow-doctor` to audit routing docs against config.
- `fish-alias` only if abbr changes are later approved.
