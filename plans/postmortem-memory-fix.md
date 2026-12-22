# postmortem-memory-fix: rename, alias and permanent-fix registry

## Scope

Amend the incident-memory skill so it (1) is renamed to `postmortem-memory-fix`
with `postmortem-memory` retained as a thin alias skill, and (2) can find and
auto-run a stored permanent fix for a known incident class.

Non-goals: no changes to reviewed incident content, no repair execution during
lookup/check/search, no edits to frozen historical benchmark snapshots.

## Assumptions

- Tracked source is canonical; `~/.agents/skills/postmortem-memory*` copies are
  deployed artifacts and get refreshed after the change.
- Registry entries are authored by a human review; the helper never invents a
  fix and never rewrites a postmortem.
- Public repo paths use the `/home/example/...` convention already in the skill.

## Decisions

- Directory rename `dot_agents/skills/postmortem-memory` →
  `dot_agents/skills/postmortem-memory-fix` (user request). A one-screen alias
  skill keeps the old name resolvable in the catalog.
- Registry file `permanent-fixes.json` (schema_version 1) beside `sources.json`.
  Fields: `id`, `symptoms`, `finding_ids`, `script`, `verification_scope`,
  `verified_on`, `destructive`, `limits`, optional `repo`.
- New helper commands: `fix-list`, `fix-search QUERY` (read-only) and
  `fix-run ID` (executes a registered script; `--dry-run` previews). `check`
  validates the registry when present.
- `search` results gain `fix` (`{id, script, run_command, scope, verified_on}`)
  when a matched finding has a registered fix, so a repeat incident auto-routes
  to the stored fix instead of re-deriving one.
- Safety: `fix-run` refuses symlinks, scripts outside the knowledge dir,
  non-regular files, missing reproducer/verify metadata, destructive entries
  without `--allow-destructive`, and unrunnable interpreters; bounded timeout;
  output tail returned; exit 1 when the script fails.
- Trigger eval: descriptions must change to expose the new name, which the
  lexical proxy penalizes. Final measured result is 67/75 against the frozen
  69/75 pre-rename snapshot. The alias is excluded from the routing catalog
  (`alias_of`), because a second near-duplicate entry adds noise without being
  routable. The one gold case is renamed to the new name (approved rename, not
  score tuning); `swarm-baseline-pre-rename.json` keeps 69/75 and the new
  `swarm-baseline.json` records 67/75 plus the pre-rename cross-reference.
- Description wording is constrained by the frozen case's exact-set expectation:
  it names unexpected test failures, failed commands/deployments and postmortem
  updates. Troubleshooting retries stay in the skill body where routing does not
  score them.

## Steps

1. Save pre-edit trigger report; capture `git status --short`.
2. Write failing tests: alias/rename assertions, registry validation,
   `fix-search`, `fix-run` containment/safety/execution, `search` fix attachment.
3. Rename dir, add alias skill, update live references (scripts, tests, README,
   dot_codex/postmortems, grok-cli-handoff, BUDGETS required paths,
   vetted-skills rows, docs/smoke-tests).
4. Implement registry loading, validation, commands, SKILL.md Fix section,
   `references/permanent-fixes.md`, workflow table rows, seed empty registry.
5. Gate records: refreshed admission costs for both names, alias exception,
   rename/trigger baseline note in `docs/skill-admissions.md`; run admission +
   vetted-skill checks.
6. Verify: unit suites, live `check`, live `fix-list`, smoke script, doctor,
   trigger eval vs new baseline; refresh config and tabulate diff.
7. Commit and push through the standing fetch-rebase-push flow.

## Risks

- Lexical routing proxy brittleness (documented above; new baseline, old kept).
- Alias skill adds recurring description tokens; recorded as a lean exception.
- `fix-run` executes code: mitigate with containment, explicit id, dry-run and
  destructive opt-in only.

## Verification evidence

Recorded in the final report: commands, exit codes, before/after accuracy, and
the exact registry safety tests.

## Deployment notes

- chezmoi strips the `executable_` prefix on deploy, so a registry `script`
  written as `scripts/executable_fix-*.sh` used to fail validation from
  `~/.agents`. `resolve_fix_script` now tries the registered name and its
  `executable_`/de-prefixed sibling, refusing symlinks and paths outside the
  knowledge dir either way.
- `~/.agents/skills/postmortem-memory/**` was listed in the machine-local
  `migrationPreservedTargets` (it held `/home/example` placeholders at cutover),
  so chezmoi would never update the stale long-form `SKILL.md`. Dropping those
  thirteen targets (backup at `/tmp/opencode/postmortem-rename-backup/`) let the
  thin alias deploy; the stale duplicate `references/`, `scripts/` and
  `sources.json` copies were then removed from that directory only. Tracked
  source was already complete under `postmortem-memory-fix`.
- Evidence: repo and deployed `postmortem-memory/SKILL.md` byte-identical; live
  `fix-list` resolves
  `/home/kevin/.agents/skills/postmortem-memory-fix/scripts/fix-gpg-agent-pinentry-stuck.sh`;
  live `fix-run ... --dry-run` exits 0; `test_postmortem_memory` 61/62 (only the
  pre-existing sanitized-root ledger failure); doctor reports no postmortem
  findings.
