# `gh-publish` public-GitHub launch skill — PASS (2026-12-26)

Explicit user request for a skill that makes a repository look impressive on
GitHub with a launch-ready README, a catchy About description, topics, real
screenshots and a social preview. The existing `readme` skill already owned
README truth-auditing and screenshot capture, so a second skill would have
duplicated a live job. The user chose MERGE: `gh-publish` becomes the survivor
and owns the whole public launch surface; the `readme` row stays in the roster
as MERGED-INTO for history and as a precedent ID.

Measured source: description 305 B, body 5493 B; value 4, uniqueness 2,
cost 213.575, score 4.682. Closest precedents: `existing:readme` (the merged
audit and screenshot job), `existing:gh-prior-repos` (GitHub-facing research)
and `existing:playwright` (browser capture for real screenshots). Frozen
routing case `intake-readme` now expects `gh-publish`; the case ID is retained
so the merge stays traceable. The deterministic trigger baseline was refreshed
with the same 73/81 exact-set accuracy and an unchanged per-case result.

The privacy gate, the no-fabrication rule and the settings/manual-step split
follow the prior README contract: real state only, no secrets, no fake metrics,
and no publishing beyond the repository's normal delivery authorization.

## Blink review · PASS · 2026-12-28

The requested preview check extends gh-publish. GitHub prior-art search and
Playwright capture do not trace the metadata behind a shared link. Keep the
same routing case and precedents above.

- gh-publish V4 U2, description 219 B, body 7442 B, cost 240.8, score 4.15.
- Chrome preview rule with Blink V4 U2, 165 B, cost 41.25, score 24.24.

The December 29 recheck measured 219 B for the description and 8215 B for the body. Cost 260.125, score 3.84. The routing case stayed unchanged.

## Blood app owner · PASS · 2026-12-30

A checkout without a remote prompted a personal-account lookup. Default to
`blood-stack/<repo>` for Blood apps. The existing gh-publish skill owns target
selection. Blood-app covers implementation and gh-prior-repos covers research.
Keep the trigger and routing cases unchanged.

Value 4, uniqueness 2, description 219 B, body 8432 B, cost 265.55, score 3.77.
