# Make the `reusable-script` skill earn its place

Repo: `/home/kevin/linux-config`. Work only inside it, with normal session
permissions.

## Target

Edit `dot_agents/skills/reusable-script/SKILL.md` so a model that loads it after
a bare `script` request produces a correct, verified script instead of a
plausible one. Do not add a new `script` skill: the `lean-instructions` gate
already DENies it as a duplicate of this one.

## Hard constraints

- Description stays under 400 UTF-8 bytes and keeps the `script` token.
- Body stays under 300 lines and keeps its existing Markdown headings style.
- Never weaken an existing rule; add only rules that trace to an observed
  failure or a repo gate. No overlap with `cli-output` (presentation),
  `fish-alias` (shortcuts), `postmortem-memory-fix` (failure records); name
  them instead of duplicating them.
- Do not touch unrelated dirty files in the repo.

## Repo facts (verify, do not trust)

- Current: description 264 B, body 4018 B, 75 lines, weighted cost
  `desc/4 + body/40` = 166.45.
- Gates: `./scripts/trigger-eval --check` (baseline exact-set 69/77 = 89.61%,
  micro F1 93.75%, gate PASS, frozen case `reusable-script-cli`);
  `python3 -m unittest discover -s tests -p test_skill_admissions.py` (one
  pre-existing failure set — `plan`, `handoff-sa`, `img-gen`,
  `postmortem-memory-fix` stale costs — which must remain the only failures);
  `./scripts/sync-vetted-skills --check` (must not list `reusable-script`).
- Admission records to update in the same change: `docs/skill-admissions.md`
  (ledger JSON entry), `docs/skill-admissions-reusable-script.md`, and
  `dot_agents/skills/lean-instructions/references/vetted-skills.md` (table row
  plus calibration JSON with `description_sha256` =
  `hashlib.sha256(desc.encode()).hexdigest()`).
- Budgets: `benchmarks/trim/BUDGETS.json`. Live target:
  `~/.agents/skills/reusable-script/SKILL.md`, applied with
  `chezmoi apply ~/.agents/skills/reusable-script/SKILL.md`.
- The word `script` routes today only because the description carries the
  token; the body has no self-audit checklist.

## Observed failures to fold in

1. Name mismatch: a script stored as `scripts/executable_ai-setup-post`
   installed as `ai-setup-post`, but `argparse(prog=...)` and the usage header
   still said `executable_ai-setup-post`, so `--help` lied.
2. A missing `--from-file` input exited 1 while the contract reserves 2 for
   usage/validation errors.
3. A `--plain` mode once leaked emoji because the marker swap was hand-written,
   not asserted.
4. No "before you claim done" checklist existed, so verification was
   improvised per task.

## Candidate beam (write three, pick by gate)

- A. Minimal diff: five additions — installed-name consistency, exit-code map
  including bad input files, machine-output assertion, a claim-done checklist,
  "when not to write a script".
- B. Structure-first: rewrite as Gate → Write → Verify with the checklist
  inside Verify.
- C. Examples-first: one worked flag table for a real repo script
  (`ai-setup-post`) plus the checklist.

Compare only on: gate pass, description bytes, body lines, trigger accuracy,
and whether every rule maps to a listed failure. Keep the cheapest candidate
that keeps all rules.

## Steps

1. Baseline the three gates and record the numbers.
2. Add a "before you claim done" checklist of at most seven items, each
   checkable by one command or observable result.
3. Add the installed-name rule, the exit-code map (0 ok, 2 usage/bad input,
   3 runtime; never 1 for bad input), and the machine-output rule
   (`--plain`/`--json` output asserted glyph-free and parseable in a test).
4. Add "when not to write a script": one-off commands, alias-only shortcuts,
   or pure test fixtures.
5. Recompute bytes, weighted cost, and score `(2*4+2)/(cost/100)`.
6. Update the three admission records with measured values.
7. Re-run every gate. If exact-set accuracy drops below 89.61% or the
   `reusable-script-cli` case stops matching, revert the description edit and
   retry without it.
8. Apply live, diff live against repo, then smoke: `ai-setup-post --help`,
   `ai-setup-post --bogus` (expects exit 2), `python3 -m unittest
   tests.test_ai_setup_post`.
9. Commit only the touched files, then fetch-rebase-push.
10. Report the `git diff --stat` table and actual gate output.

## Output

Report baseline versus final gate numbers, description/body bytes and cost, the
added rules with the failure or gate each traces to, live-apply proof, commit
id, diff table, and anything left unverified. If a gate fails, say so plainly
instead of claiming success.
