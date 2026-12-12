# fm-verify-keys first live run: Fable thinking schema rejection

Date: 2026-12-12. Status: fixed and verified.

## Symptom and impact

First live `fm-verify-keys` run (user-invoked, real keys) passed the fish
guard, keys checks, and NEON_OK, but both Fable calls returned HTTP 400
`invalid_request_error`: `"thinking.type.enabled" is not supported for
this model. Use "thinking.type.adaptive" and "output_config.effort"`.
Requests `req_011ChxPHc1Cc3Cixj2kqN1Qy` and `req_011ChxPHdFMZCP5XCLR8sBWu`
were rejected; rejected calls are not billed. No cost, no credit drain.

## Root cause

The user-supplied conversion doc specified the older Anthropic thinking
contract (`"thinking": {"type": "enabled", "budget_tokens": 8192}`). The
`claude-fable-5-2` API now requires `{"type": "adaptive"}` plus
`"output_config": {"effort": ...}`. The spec was copied verbatim into
`fm-plan-review` and the billing probe without a live call, and no public
source had yet been checked for the newer schema.

## Resolution

- `fm-plan-review` `call_fable`: `thinking` → adaptive, `output_config`
  `effort: "high"` (preserves the doc's high-reasoning intent),
  `max_tokens` 16384 unchanged.
- `fm-verify-keys` billing probe: `effort: "low"`, `max_tokens: 200`
  (minimal cost probe).
- Both compiled, `chezmoi apply` to `~/.local/bin/`, then a fresh live
  run.

## Verification

Fresh `fm-verify-keys` run: fish guard clear; `GEMINI_API_KEY` and
`ANTHROPIC_FABLE_API_KEY` masked-present; `NEON_OK` live; `FABLE_OK`
live; billing probe 200 with `req_011ChxPKhpFQLkmQkLRZcTkp`, input 23 +
output 9 tokens billed — proof of live keys and prepaid-credit billing
(zero balance would return `400 credit_balance_too_low`). Exit 0.

## Follow-up and learning

The smoke gate caught the stale schema before any real Firstmate review
work depended on it. Lesson: for brand-new or fictional-dated model
identities, make one minimal live call before freezing payload shapes;
tool specs copied from planning docs are unverified until the first 200.
Doc-source `fm-plan-review` and `fm-verify-keys` remain the source of
truth via `dot_local/bin/executable_*`.
