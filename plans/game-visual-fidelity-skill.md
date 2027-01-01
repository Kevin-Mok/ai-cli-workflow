# Game Visual Fidelity Skill

## Scope

Add a repo skill, `game-visual-fidelity`, from the user's pasted 21-lever game
fidelity checklist (materials, lighting, geometry, camera/post). It fires on any
game visual work and on asset-gen prompts, and both routes a "looks flat" complaint
and gates a look pass before calling it done.

## Decisions

- Name `game-visual-fidelity`; broad scope (browser/Blood/engine scenes, Blender
  renders, texture/model prompts).
- Shape: complaint router plus ordered fidelity pass plus verification, because
  the levers only work in order.
- Not gameplay feel (`browser-game-feel`) or frame budget (`web-fps`); the
  description names both exclusions.
- Fixed budget first: description under 400 bytes, body under 300 lines.

## Steps

- [x] Write `dot_agents/skills/game-visual-fidelity/SKILL.md` (desc 379 B, body 9736 B, 190 lines).
- [x] Evals: three cases with graders under `evals/`, with-skill and baseline runs in `/tmp/opencode/game-visual-fidelity-workspace/iteration-1`.
- [x] Routing case `game-visual-fidelity-pass` in `benchmarks/trim/swarm-cases.yaml`; baseline refreshed at 90/99.
- [x] Admission PASS shard, `vetted-skills.md` row and inventory entry, admission note.
- [x] Gate checks: `tests/test_skill_admissions.py` (7 tests OK), `scripts/trigger-eval --check` PASS.
- [x] Prove trim-benchmark and sync-vetted-skills failures pre-exist: same errors on a `git archive HEAD` copy in `/tmp/opencode/lc-head`.
- [x] Grade courtyard runs, aggregate benchmark (with 16/16, baseline 15/16, +6.7pp), open the eval viewer at `http://127.0.0.1:3117`.
- [x] `refresh-config` so the skill installs live; `~/.agents/skills/game-visual-fidelity` and the `~/.claude` link match the repo.
- [ ] Apply viewer feedback if it asks for more; commit and push.

## Risks

- Strong models already know generic PBR advice; the skill must earn its place on
  ordering and verification, not vocabulary. Eval results must be read honestly.
- The levelled checklist could overfit 3D; the prompt section keeps 2D and
  asset-gen work covered.
