# GitHub dark theme skill — PASS (2026-12-23)

Kevin asked for a `dark-theme` skill in the GitHub dark color scheme and for
Lavish artifacts to look that way by default.

## Gate

- Precedents: `existing:frontend-design` (general UI generator, mid score),
  `existing:impeccable` (Refinement, not palette ownership). No survivor owns a
  fixed design-token palette; this is not a duplicate of either.
- Measured cost: description 254 B = 63.5 tok, body 5448 B = 1362.0 tok,
  weighted cost 199.7. Value 4 (explicit user request, every artifact and
  dashboard), uniqueness 2 (no palette owner; the two design umbrellas are
  general generators). Score = (2×4+2)/1.997 = **5.01**, above the cutoff
  (v≥2, u≥1, score≥1).
- Trigger-first description; body 123 lines, under the 300-line / 9 KB budgets.
- Structured ledger: `docs/skill-admissions.md` records the PASS inside the
  20,000-byte cap (19,700 B). Space came from moving the rejected duplicate
  `anthropic-frontend-design` record into the `current-main` archive, which the
  admission tests merge back for validation, and shortening the prose history
  pointer to `docs/skill-admissions-<name>.md` records.
- Calibration: `existing:dark-theme` row plus active inventory entry in
  `dot_agents/skills/skill-audit/references/vetted-skills.md`;
  `scripts/sync-vetted-skills --check` keeps its pre-existing 17 errors and adds
  none.
- Routing: case `dark-theme-artifact` appended to
  `benchmarks/trim/swarm-cases.yaml`; the deterministic lexical proxy routes it
  to `dark-theme` alone. `swarm-baseline.json` refreshed to 71/79 (89.87%),
  still above the 89.74% snapshot.

## Behavior

- `references/lavish.md` now mandates the GitHub dark palette for artifacts
  without an explicit other look, and the skill carries the tokens, a
  copy-paste `<head>` block that maps DaisyUI variables onto GitHub colors, the
  surface/button/table/chart rules, the contrast floor and finish checks.
- Explicit user requests (light mode, another brand, a project's own design
  system) stay ahead of the palette; the skill is not a gate on user intent.
- Out of scope: Lavish's own editor chrome is upstream and not repo-tracked.

## Verification

- `python3 -m unittest discover -s tests -p test_skill_admissions.py` — the new
  entry validates; the same 5 pre-existing failures remain (4 stale byte counts
  and img-gen's missing precedent).
- `scripts/trigger-eval --check` — PASS, 71/79.
- `scripts/trim-benchmark --check` — pre-existing budget failures unchanged.
- `scripts/sync-vetted-skills --check` — pre-existing 17, no new.
