# web-fps admission

Date: 2026-12-28

## Request

The user invoked `skill-creator` pointing at `/home/kevin/coding/blood/bullet`
and asked for a `web-fps` skill: show FPS, keep pages and especially games
stable at 60 fps, auto-detect the device, then offer low, medium, high and epic
settings.

## Decision

PASS. Local repo skill `dot_agents/skills/web-fps`.

- Value 4: real use exists (Bullet ships this exact ladder and controller), and
  the request names the generalization.
- Uniqueness 2: no survivor owns frame delivery measurement, render-buffer
  budgeting or a quality ladder. `frontend-design` styles pages, `playwright`
  drives browsers, `tailscale-preview` exposes them.
- Description 248 B = 62 tokens; body 9920 B; cost 310.0; score 3.2258.
- Size budget: 227 SKILL.md lines and 248 description bytes, inside the 300-line
  and 400-byte limits. Body extra material lives in
  `references/frame-budget.md` and `assets/web-fps.mjs`.
- Closest precedents: `existing:tailscale-preview`, `existing:frontend-design`,
  `existing:playwright`.
- Routing case `web-fps-auto-quality` routes exactly through the frozen lexical
  proxy, 76/84 exact-set accuracy against the 75/83 snapshot.

## Source

The technique is extracted from Bullet's `web/runtime.js` (frame scheduler with
a 100 ms stall clamp, quarter-second FPS readout, one-second Auto windows with
asymmetric 1 s→60 s upscale backoff and a 55 fps / 10% late-frame floor) and
`web/renderer.js` (per-level pixel budgets, anisotropy taps, shadow, mipmap and
post gates), then generalized to any page or game.

## Evidence

- `tests/test_skill_admissions.py`
- `scripts/trigger-eval --check`
- `scripts/trim-benchmark --check` (pre-existing instruction-budget failures
  remain; the new skill is inside its own limits)
- `scripts/sync-vetted-skills --check`
