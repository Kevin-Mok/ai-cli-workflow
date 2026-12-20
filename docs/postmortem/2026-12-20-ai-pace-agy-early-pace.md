# ai-pace left Antigravity pace blank while early weekly burn was large

## Symptom and impact

On 2026-12-20 the Antigravity lane showed `Gemini 7d 70%` with no pace (`—`)
and `On pace` after 30% of the weekly quota was used in about 43 minutes.
`quota-axi` reported `pace.burnMultiple: 70.9142` with
`projectionConfidence: "early"` and projected exhaustion within about two
hours, but `ai-pace` discarded the burn to avoid noisy early-cycle throttles.

## Lookup and evidence

Lookup query `ai-pace agy early pace projection` found no tracked finding,
only commit `377d523` and plan `plans/agy-ai-pace-quota.md`, which removed all
early-cycle burn values. Live `quota-axi --provider agy --full --json`
reported weekly `percentRemaining: 70`, `burnMultiple: 70.9142`,
`projectionConfidence: "early"`, and `projectedExhaustedAt` about 1h43m ahead.

## Cause and remedy

`build()` in `dot_local/bin/executable_ai-pace` set `burn_multiple` to `None`
for any early projection, blanking the pace column and lane status. The fix
adds `early_burn_multiple()`, which computes burn against elapsed window time
floored at one day for multi-day windows (or 25% of shorter windows). A
nearly unused weekly window stays non-throttled while 30% used in the first
hour becomes `2.1x fast · ease off` / `Throttle`.

## Verification

- RED: new regression failed with `burn_multiple None` instead of `2.1`, and
  the 96%-remaining test failed on expected non-throttle status.
- GREEN: `python3 -m unittest tests.test_ai_pace_agy tests.test_ai_pace_lanes`
  passed 95 tests.
- Live source render showed `Antigravity ... Gemini 7d 70% 6d 23h 2.1x fast ·
  ease off Throttle`, matching 30% weekly usage in the first hour.

## Learning

No new generalized finding beyond recording
`local-ai-pace-early-projection-floor` in operational drift: an early
projection needs a time floor rather than either raw extrapolation or blanking
pace completely.
