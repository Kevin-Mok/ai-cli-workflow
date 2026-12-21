# web-handoff ai-pace branch and ds-1214 pace diagnostic

## Purpose

Update `web-handoff` so quota/plan handoffs always collect fresh `ai-pace`
evidence and frame ds-1214 pace decisions explicitly, then produce the
paste-ready diagnostic asking what plans sustain ds-1214 at the measured pace.

## Scope And Constraints

- Files: `dot_agents/skills/web-handoff/SKILL.md`, `docs/skill-admissions.md`,
  new `docs/ds-1214-same-pace-gemini-diagnostic.md`, this plan.
- Keep description triggers unchanged; body stays concise and privacy-safe.
- Never include secrets, account IDs, raw prompts, or message bodies.
- Protected dirty work observed before edits: `docs/smoke-tests.md` and
  untracked jarvis cap files, `os`, `subprocess`, `sys`; do not stage or touch.

## Implementation

- [x] Add the ai-pace collection/framing guidance to `web-handoff/SKILL.md`.
- [x] Refresh measured `web-handoff` costs in `docs/skill-admissions.md`.
- [x] Write the fresh ds-1214 same-pace Gemini diagnostic under `docs/` with
      measured `ai-pace` data, a temp attachment dir, and labeled chat lines.
- [x] Run skill admission tests, apply live skill, and verify live matches source.
- [ ] Commit only this task's files and push.

## Verification

- `python3 -m unittest discover -s tests -p test_skill_admissions.py`
- `python3 -m unittest tests.test_skill_admissions tests.test_vetted_skills`
- `diff ~/.agents/skills/web-handoff/SKILL.md dot_agents/skills/web-handoff/SKILL.md`
- Fresh `ai-pace --details --plain` / `--json` snapshot timestamp matches doc.

## Evidence

- Live apply: scoped `chezmoi apply ~/.agents/skills/web-handoff/SKILL.md`;
  `diff` returned `LIVE_MATCH`.
- `python3 -m unittest tests.test_skill_admissions`: only pre-existing unrelated
  `xqc-swarm: costs stale against current source` failure.
- `python3 -m unittest tests.test_vetted_skills`: only pre-existing unrelated
  coordinated-plan/openai-docs/ponytail inventory and overlap failures.
- Fresh snapshots: `Sun 2026-12-20 19:03 EST`; ledger size 19,986 bytes.
- Attach dir: `/tmp/web-handoff-ai-pace-PobeWA` (5 copied files).

## Rollback

Revert the focused commit and apply live config; no runtime behavior changes.

## Progress

- [x] Read skill, ai-pace state, admission ledger, and protected dirty state.
- [x] Captured fresh ai-pace snapshots and built the five-file attachment set.
