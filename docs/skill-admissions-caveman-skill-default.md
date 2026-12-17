# Caveman skill as default voice — PASS (2026-12-15)

Supersedes [the 2026-12-12 embedded-rule record](skill-admissions-caveman-response-rule.md).
Kevin asked explicitly: use the GitHub Caveman skill, update it every day, and
use it by default for all harness output. This reverses the earlier choice to
embed a 211-byte rule instead of loading the skill body.

## Gate

- Precedents: `pr-16:caveman` (DENY 2026-10-22), `existing:cli-output`,
  `existing:feedback-memory`. The DENY would_change condition was "repeated
  explicit demand and measured response benefit; minimal install". Repeated
  demand is now on record, and install cost is zero new machinery: the skill
  rides the existing `caveman` Claude marketplace entry that
  `skills-update.timer` already pulls daily.
- No duplicate: the repo adds no second skill copy and no `dot_agents/skills`
  entry. One upstream checkout is symlinked into `~/.agents/skills/caveman` and
  `~/.codex/skills/caveman` by `scripts/link-caveman-skill`, called from
  `claude-plugins-sync`. Claude keeps loading the plugin directly.
- Canonical `AGENTS.md` rule: 529 UTF-8 bytes = 132.25 weighted tokens,
  body 0. Value 4 (explicit demand, cross-harness default), uniqueness 2.
  Score = 10 / 1.3225 = 7.56. Trigger-first wording.
- Size: `AGENTS.md` was already past the historical 9 KB/150-line budget
  before this change; this is a disclosed user-directed exception, not a new
  regression.
- Lean-instructions ledger (`docs/skill-admissions.md`) keeps `caveman` DENY:
  no repo skill is admitted, so the catalog and its measured costs are
  unchanged. This record covers the always-loaded rule only.

## Behavior

- Rule scope: OpenCode, Codex, Claude Code, Firstmate, subagents, Plan mode.
- Skill exceptions stay authoritative: code, commits, docs, and safety
  clarifications stay plain.
- Daily refresh: `skills-update` (09:00) updates the marketplace checkout, then
  relinks both agent skill directories. A stale hand-installed copy is moved to
  `~/.local/share/caveman/retired/`, never deleted.
- `ai-pace` `CAVEMAN_RULE`, injected into the generated `~/.claude/CLAUDE.md`
  block, now names the skill instead of restating the style.
- `run_after_link-agents.sh` resolves a worktree source to the main checkout, so
  a live harness link cannot follow a lagging feature branch.
- Verification: `tests/test_caveman_harness_output.py` renders the wiring
  scripts against a fixture HOME, checks the live links and skill copies, and
  with `CAVEMAN_LIVE=1` calls OpenCode, Codex and Claude and requires each to
  name `caveman` and answer in one terse line.
- Discord/Jarvis wiring (2026-12-17): `executable_jarvis` seeds its neutral
  state-home `AGENTS.md` and `CLAUDE.md` with the persona line plus instructions
  to load `caveman` for Discord replies and follow `discord-output` for message
  formatting, mentions and splitting. The legacy persona-only file upgrades on
  bridge start; custom state-home prompts are preserved. `skills-update` mirrors
  the repo-tracked `discord-output` skill into `~/.claude/skills` alongside the
  `~/.agents/skills` copy used by OpenCode.
