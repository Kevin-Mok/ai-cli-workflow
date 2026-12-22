# Postmortem: the plan skills routed Plan-mode output to a harness plan directory

Two skill bullets told a Plan-mode agent to keep its plan in the harness plan
directory, contradicting the canonical AGENTS.md policy and two feedback entries.

Status: resolved.

## Symptom and impact

- On 2026-12-22 a Plan-mode session wrote its plan under `~/.opencode/plan/`
  instead of the owning repository. The session followed `plan` and
  `plan-metaprompt`, which both allowed or required a harness plan file first.
- Impact: the plan was untracked, so no worker could read it from a checkout,
  nothing reviewed it in Git, and a new session or worktree lost it. No code or
  data was lost; the plan itself was still readable on the machine.

## Evidence

- `dot_agents/skills/plan/SKILL.md` `## Where` said: "Plan mode that allows
  only the harness plan file (Claude, OpenCode/Z.ai): write the full plan
  there; the first step after approval copies it to `plans/<slug>.md`".
- `dot_agents/skills/plan-metaprompt/SKILL.md` `## When the two skills
  disagree` said: "Plan mode: keep the full prompt inside the harness plan. The
  first step after approval saves it to `prompts/<slug>.md`".
- Canonical `AGENTS.md` (and `dot_codex/AGENTS.md` line 126) says plan-mode
  plans, metaprompts and similar artifacts "are also saved under `plans/`,
  `prompts/`, or `docs/`, never only in chat or a harness plan directory".
- `dot_agents/skills/feedback-memory/feedback.log` line 75 (2026-12-16) keeps
  Claude Code plans in `lc` as tracked `plans/<slug>.md`, and line 85
  (2026-12-18) extends that to every harness Plan mode.
- Both skills are audited KEEP entries, so the harness loaded them by
  description on exactly this task: `existing:plan` (value 4) and
  `existing:plan-metaprompt` (value 3) in
  `dot_agents/skills/skill-audit/references/vetted-skills.md`.
- A repo-wide search for `opencode/plan`, `claude/plans` and `harness plan` in
  `dot_agents/skills` and both AGENTS files now finds only the corrected
  prohibition, the two feedback entries and the canonical policy line.

## Root cause

The two skill clauses were written when a harness Plan mode could write only
its own plan file, and they encoded that harness limitation as policy. The
canonical AGENTS.md rule and the user's feedback entries were updated later,
but these two bodies were not reconciled. A loaded skill body sits closer to the
task than the always-loaded instruction body, so the agent obeyed the stale
clause. The gate that should catch this (skill-audit) scores value, uniqueness
and cost; it does not compare a skill body against the instruction policy, so
the contradiction persisted through several admission passes.

## Resolution

- `plan`: replaced the harness-file bullet with "Plan mode changes nothing:
  write the plan to `plans/<slug>.md` in the owning repository and commit it
  there (Claude, OpenCode/Z.ai included). When the active agent cannot write
  files, stop and say so; ask the user to switch to an agent that can. Never
  draft a plan in a harness plan directory."
- `plan-metaprompt`: replaced the harness bullet with the same rule for both
  artifacts, including the `docs(plan): add <slug>` commit before handoff.
- Re-ran the `skill-audit` admission gate for both skills: PASS. plan value 4,
  uniqueness 1, cost 113.45, score 7.93. plan-metaprompt value 3, uniqueness
  1, cost 84.275, score 8.31. Closest precedents: plan-metaprompt and
  context-handoff for `plan`; plan and metaprompt for `plan-metaprompt`.
  Recorded in `docs/skill-admissions.md` and
  `docs/skill-admissions-current-main.json`; byte counts refreshed in both
  files and in `vetted-skills.md`.
- Descriptions were not edited, so trigger routing is unchanged.

## Minor second item: the orchestrator's first bulk-edit script aborted

The orchestrator's first bulk-edit script aborted on a wrong match string
before writing anything. The script asserts every match before it writes, so
the mismatch stopped the run with both skill files untouched and no partial
edit. The worker then applied each replacement separately with an exact-match
edit, which failed loudly on indentation in the same way and was retried with
the correct indentation. Resolution: no repair was needed; the abort was a
safe failure mode, and it is worth keeping for future bulk edits.

## Verification

- Admission gate before the edit: unittest FAILED with 4 errors (plan,
  xqc-swarm, handoff-sa costs stale; img-gen precedent absent); trigger-eval
  exit 0 (70/78, gate PASS); trim-benchmark exit 1 (AGENTS.md and loaded_bytes
  budgets, pre-existing); sync-vetted-skills exit 1 (17 pre-existing
  missing/stale entries).
- After the edit: unittest still exits 1 but only for the three unrelated
  pre-existing entries (xqc-swarm, handoff-sa, img-gen); both plan entries
  dropped off the stale-cost list. trigger-eval exit 0. trim-benchmark exit 1
  with the same five AGENTS.md/loaded_bytes budget lines. sync-vetted-skills
  exit 1 with the same 17 entries, because descriptions are unchanged.
- Measured sizes after the edit: `plan` 147 description bytes and 3068 body
  bytes; `plan-metaprompt` 142 and 1951. The ledger stays inside its 20000-byte
  test limit after the count refresh.
- `python3 dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py
  check --postmortem` accepted this report and its ledger record.

## Lookup record

- Queries: "plan written to harness plan directory instead of repo",
  "skill routes plan into harness directory".
- Matches: `ext-optional-path-discovery` (paths-ownership) covers inherited
  workflow paths and optional-path discovery; it is adjacent but does not cover
  instruction text that contradicts a canonical policy. `fix-search` returned
  no registered fix for this class.
- Applicability: rejected as non-applicable. The failure was not a missing path
  or a shared-output race; the repository path existed and was writable, and
  the agent chose the harness path because a skill body said to. Diagnostic
  evidence used instead: the two quoted skill bullets, the canonical AGENTS.md
  and feedback lines they contradict, and the audit entries that show both
  skills load on plan requests.

## Follow-up

- Extend `skill-audit`'s admission gate with a cheap routing check: a skill
  body that names a harness artifact directory (`~/.claude/plans`,
  `~/.opencode/plan`) for a durable artifact fails the gate unless it states
  the canonical `plans/`, `prompts/` or `docs/` destination.
- Recheck other always-loaded instruction copies (`dot_codex/config.toml`
  developer instructions, Claude/Codex skill mirrors) for the same stale
  harness-directory wording; the source fix here only covers the two repo
  skills.
- Apply the live copies with `refresh-config` outside this worktree; the
  worktree commit alone does not update installed skills.

## Permanent fix

- `fix-search "skill routes plan into harness directory"` returned no entry.
  None was registered: the durable repair is tracked skill text plus the
  admission gate, and a one-shot script cannot rewrite future skill bodies.

## Remaining limits

- The three unrelated admission failures (xqc-swarm, handoff-sa stale costs and
  the img-gen precedent) were left alone as pre-existing work outside this
  task; the unittest suite therefore still exits 1.
- The fix is proven on repo text and the admission ledger, not on a fresh
  harness session. Live behaviour changes only after the skills are reinstalled.
