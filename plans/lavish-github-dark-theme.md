# Lavish artifacts in GitHub dark

Status: implemented (2026-12-23)

## Purpose

Every Lavish artifact, dashboard, mockup, chart and page made without an
explicit other look renders in the GitHub dark palette, so review surfaces match
github.com: `#0d1117` canvas, `#161b22` panels, `#30363d` borders, `#f0f6fc`
text, GitHub status and series colors. A new repo skill `dark-theme` owns the
palette; `references/lavish.md` points every artifact author at it.

Observable outcome: a fresh agent drafting a Lavish artifact, with no other
design direction, produces HTML whose `body` background computes to `#0d1117`,
panels to `#161b22`, edges to `#30363d`, text to `#f0f6fc`.

## Context and scope

- `dot_agents/skills/` is the repo-authored skill source; chezmoi/`refresh-config`
  mirrors it into `~/.agents/skills` and `~/.claude/skills`.
- Lavish design guidance (`lavish-axi design`) defaults to DaisyUI
  `data-theme="luxury"`. Lavish never injects a design system, so our own skill
  and reference must override that default; upstream files stay untouched.
- Admission machinery: `docs/skill-admissions.md` (structured ledger, hard
  20,000-byte cap), `docs/skill-admissions-notes.md` (dated records),
  `dot_agents/skills/skill-audit/references/vetted-skills.md` (calibration),
  `benchmarks/trim/swarm-cases.yaml` + `swarm-baseline.json` (routing proxy),
  `tests/test_skill_admissions.py`.

Non-goals: no change to Lavish's own editor chrome (upstream, not repo
tracked); no restyle of historical `.lavish` artifacts; no new AGENTS.md rule.

## Settled assumptions

- "Lavish editor always GH dark" means the artifacts we author and review, not
  the Lavish server UI. If the chrome is meant, that is a separate upstream
  patch and must be asked for explicitly.
- An explicit user light/brand request wins over the default; the skill is not a
  hard gate on user intent.
- The skill body stays under the 9 KB instruction budget and 300 lines; no
  reference split is needed.

## Checklist

- [x] Record pre-existing dirty work: `README.md`, `docs/smoke-tests.md`,
      `scripts/executable_wallpaper-resort`, `tests/test_wallpaper_resort.py`
      (untouched by this work).
- [x] Record gate baseline: `test_skill_admissions` FAIL (5 stale costs /
      img-gen precedent), `trigger-eval --check` PASS 70/78,
      `trim-benchmark --check` FAIL (budget), `sync-vetted-skills --check`
      FAIL (17 missing/stale) — all pre-existing.
- [x] Write `dot_agents/skills/dark-theme/SKILL.md` (palette, paste-in CSS,
      surfaces, charts, contrast, non-goals, finish check).
- [x] Write skill-creator eval cases and run 3 prompts with/without the skill.
- [x] Add `references/lavish.md` theme mandate and catalog entry.
- [x] Admission: measured value/uniqueness/cost/score, per-candidate record,
      notes line, structured ledger entry inside the byte cap.
- [x] Calibration: `existing:dark-theme` in vetted-skills, one routing case,
      refreshed `swarm-baseline.json`, updated frozen expectations.
- [x] Run gates and skill-creator reviewer; apply live (scoped because refresh-config stopped on unrelated drift).
- [x] Commit and push in one focused change.

## Risks and rollback

- Ledger cap: adding an entry needs prose compaction; if the cap cannot be met
  honestly, record the gate manually in notes and say so.
- Routing baseline refresh changes a frozen expectation; the new case is
  appended, never edited to pass.
- Palette hard-coding can fight a project's own design system; the skill's
  first rule keeps the project's system and the user's request ahead of it.
- Rollback: delete `dot_agents/skills/dark-theme/`, revert the reference and
  catalog lines, the ledger/notes/calibration entries, and the appended case.

## Verification

- `python3 -m unittest discover -s tests -p test_skill_admissions.py`
- `scripts/trigger-eval --check`
- `scripts/trim-benchmark --check`
- `scripts/sync-vetted-skills --check`
- `python3 -m scripts.aggregate_benchmark` in the skill-creator workspace and
  the generated reviewer
- Fresh-agent runs: GitHub palette present without the skill's absence in the
  baseline; explicit light request respects light.

## Progress and evidence

- Skill measured: description 254 B = 63.5 tok, body 5448 B = 1362 tok,
  weighted cost 199.7, score 5.01 (V4 U2). Lines 123.
- skill-creator runs (3 prompts x with/without, `/tmp/opencode/dark-theme-workspace/iteration-1`):
  with skill 4/4, 4/4, 4/4; baseline 2/4, 2/4, 4/4 (light-brand control).
  Benchmark: with 100% vs without 66.7%, delta +0.33; no timing or token counts
  were delivered by the run notifications.
- `python3 -m unittest discover -s tests -p test_skill_admissions.py`: the
  dark-theme entry and frozen corpus validate; the same 5 pre-existing failures
  remain (4 stale byte counts, img-gen precedent). No dark-theme error.
- `scripts/trigger-eval --check`: PASS, 71/79 (89.87%), gate PASS.
- `scripts/trim-benchmark --check`: FAIL, the same pre-existing budget failures
  (AGENTS.md bytes/lines, loaded_bytes); skills_count now 51.
- `scripts/sync-vetted-skills --check`: 225 entries, the same 17 pre-existing
  missing/stale; none added.
- Live: `~/.agents/skills/dark-theme` and `~/.claude/skills/dark-theme` (symlink)
  carry the repo SKILL.md byte-identical (sha256 `1aab5bec...`); the theme
  mandate applied to `~/.codex/references/lavish.md`.
- `refresh-config` stopped on unrelated local drift, so the two managed targets
  were applied with scoped `chezmoi apply`; no unrelated repo file was copied
  in or staged.

## Follow-up: dark review surface

- 2026-12-23 user rejected the white skill-creator review page, which also
  showed `.html` outputs as raw source. Added `scripts/dark_review.py`: it runs
  the upstream generator in `--static` mode, then injects the GitHub dark
  palette, an iframe preview per HTML output with a View source toggle, and
  drops `.keep` blocks. Verified by headless Chrome screenshot: dark chrome,
  rendered dashboard, no placeholder files.
- The viewer is never patched upstream; the post-process stays a repo tool.

## Review notes

- Assumption recorded: artifact palette, not Lavish's own editor chrome.
- Ledger compaction moved the rejected `anthropic-frontend-design` duplicate to
  the `current-main` archive (merged back by the tests) to stay under 20 KB.
