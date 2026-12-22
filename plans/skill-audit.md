# Skill audit: replace lean-instructions and cull the live catalog

Give one skill the job of deciding which skills earn their token cost, then use
it on the live machine.

## Context

The approved October cull removed 39 skills from this repo, but `chezmoi apply`
does not delete live copies, so nearly all kept loading. Three plugins with no
recorded use took about a third of the skill listing. `lean-instructions` was
itself 17 KB per load, mostly history.

## Decisions (user, 2026-12-22)

- Archive culled skills outside every skill path; never delete.
- Disable the `sentry-skills`, `emil` and `higgsfield` Claude plugins.
- Replace `lean-instructions` with one skill, `skill-audit`.

## Progress

- [x] `scripts/executable_skill-audit` with tests written first
- [x] Skill body, technique log moved to a reference, live references renamed
- [x] Trim `brand-system-designer`, `recap`, `tailscale-preview`
- [x] `/cp` runs `commit-plan-push` in planning-only mode
- [x] Compare runs with and without the skill
- [x] Apply live: install, archive, disable plugins
- [x] Commit and push

## Left alone

- `transcribe` and `pdf`: culled in October, but used since. Live-only.
- `cto-jarvis`: deleted 2026-12-22 (unused, stale, not used by the Discord bridge).
- `superpowers`: retired in the repo, still loaded by OpenCode.
- `no-mistakes`: Firstmate depends on its CLI.

## Evidence

- Listing, same skill sources: 324 skills and 14,382 tokens before, 221 skills
  and 6,795 tokens after. 49 skills archived to
  `~/.local/share/skill-archive/2026-12-22`.
- Toy catalog, five skills: no visible gain. The run without the skill did
  better on a stale skill, so generic advice was cut and the stale-facts rule fixed.
- Live read-only audit: clear gain. The run without the skill charged hidden
  `pstack` skills 4,126 tokens (actual 74), proposed removing `last30days`
  against an explicit KEEP, and proposed re-tracking 52 culled live skills. The
  run with the skill avoided all three and found that `~/.codex/skills` was not
  scanned; that is fixed.
- One run per arm on one model, so this is a sanity check, not a benchmark.
- Affected test files fail only where they failed before this change.
