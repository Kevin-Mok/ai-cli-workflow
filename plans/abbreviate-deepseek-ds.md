# ExecPlan: Abbreviate DeepSeek as `ds`

## Scope

- Add durable preference to `AGENTS.md` and `feedback.log`.
- Abbreviate `deepseek` (case-insensitive) to `ds` in human-facing `ai-pace`
  render, context, history, apply, route, and benchmark output.
- Keep exact real model IDs in config writes, JSON state, and machine commands.

## Lean Instructions Gate

- Verdict: PASS. One short always-on display rule; no skill added; avoids
  repeated long model spelling in terse caveman output. Existing feedback-memory
  guidance covers preference logging, so no duplicate log or skill.
- Cost: one AGENTS line (about 170 bytes, ~42 recurring tokens), disclosed.

## Checks

- [x] Failing regression test added for render/context abbreviation.
- [x] Implemented display-only `abbrev_ds` helper and applied to human outputs.
- [x] Durable feedback + AGENTS rule + smoke expectation updated.
- [x] Focused `ds` regression and full `tests.test_ai_pace_lanes` pass (63 tests).
- [x] Live config restored to free default; `~/.local/bin/ai-pace` matches source.
- [x] Live `ai-pace --plain`, `--details`, `--context`, `--model-bench`, and
  `--debug` have no `deepseek`; `--model editor` and `--json` keep exact IDs.
