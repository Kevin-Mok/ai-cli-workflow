# gh-publish launch pass

Status: complete
Owner: Kevin
Skill: `gh-publish`

## Scope

Public GitHub surfaces for `Kevin-Mok/ai-cli-workflow` (PUBLIC):

- root `README.md` audit against `dot_agents/skills/gh-publish/references/readme-contract.md`
- About description, repository topics, social preview card
- the broken `scripts/executable_readme` gate resolver

Out of scope: visibility, release, homepage, archive state, README rewrites beyond
the gaps found below.

## Assumptions

- The tracked README contract keeps `Tech Stack And Why Chosen` as the first
  `##` section (recruiter-facing order). The gate enforces it, so the section
  stays where it is; the gh-publish default order does not override it.
- `assets/ai-pace-dashboard.png` is real tracked `ai-pace` output and may be
  reused as the card's product visual.
- GitHub's Social preview upload has no REST/CLI endpoint; the card ships as a
  tracked PNG plus the Settings route.

## Findings before work

- Blink audit: description 200 characters, so LinkedIn (150) and Google (160)
  truncate; title 233 characters. Image is GitHub's auto-generated card (1200x600).
- Topics: `null`.
- `./scripts/executable_readme` reported `blocked`: the resolver found
  `dot_agents/skills/readme`, an empty directory left behind by the
  `readme` -> `gh-publish` rename, instead of `dot_agents/skills/gh-publish`.
- TOC omitted `Night and morning handoff` and `Migrate an existing private
  checkout`.

## Steps

- [x] Capture `git status --short` and run the privacy gate (PASS, exact index).
- [x] Fix the gate resolver to require a skill directory that contains `SKILL.md`,
      prefer `gh-publish`, and drop the empty leftover directory.
- [x] Point the README-contract test at the `gh-publish` path.
- [x] Add the two missing TOC entries.
- [x] Rewrite the About description under 140 characters.
- [x] Set 8-12 precise topics.
- [x] Add a tracked social preview card generator and a 1280x640 PNG.
- [x] Verify: readme gate, contract test, OCR of the card, Blink audit.
- [x] Commit and push.

## Verification evidence

- `./scripts/executable_readme --plain .` -> `pass_no_change`, exit 0.
- `python3 -m unittest tests.test_ai_workflow_contract -v` -> the README
  contract test passes; the two remaining failures (instruction-size budget,
  push-policy text) also fail in a pristine `git archive HEAD` copy.
- `~/scripts/readme --plain .` (installed copy) -> `pass_no_change`, exit 0.
- `~/scripts/social-preview --check --plain` -> 1280x640, 94,620 bytes, ok.
- Card OCR reads `Six AI agents.` / `One engineer.` / `Proof in the commits.`
  and the subline and footer; ink bounds keep the headline inside x 64-552.
- Blink before: description 200 chars, over LinkedIn 150 and Google 160.
  Blink after: About is 118 chars; GitHub itself appends
  ` - Kevin-Mok/ai-cli-workflow` (28), so the live `og:description` is 146 and
  LinkedIn/Google no longer truncate. Only GitHub's generated `og:title`
  (154-163) stays over platform title limits, which no About text can fix.

## Risks

- GitHub caches shared cards; the live setting stays manual.
- Card legibility at 400 px verified by rendered-text size, not by model vision.

## Review notes

- Remaining manual step: upload `assets/social-preview.png` in
  Settings -> General -> Social preview -> Edit.
- A concurrent session committed in this checkout during the pass. Its
  `fix(backup-pc)` commit swept this pass's README edits, and this pass's gate
  commit swept that session's `plans/ubuntu-upgrade.md` edit. Both commits are
  pushed and content-correct; attribution is mixed and published history is not
  rewritten.
- Two pre-existing red tests remain untouched: the instruction-size budget and
  the push-policy text check, both failing at pristine `HEAD` too.
