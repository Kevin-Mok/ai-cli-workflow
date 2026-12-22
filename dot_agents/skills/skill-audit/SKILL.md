---
name: skill-audit
description: Use to audit, trim or cull all skills, or before adding, editing or removing a skill or AGENTS.md rule.
---

# Skill Audit

A skill has two prices. Its name and description are paid in every session;
its body is paid on each load. Harnesses also cap the listing, so an unused
skill shortens the descriptions of the useful ones and makes them harder to
trigger. Keep a skill only if the agent does the job worse without it.

Pick the branch: one skill or rule changing is the **admission gate**; "all my
skills" is the **catalog audit**.

## Catalog audit

1. Measure: `~/scripts/skill-audit` lists uses, last use, listing tokens, load
   tokens, owner and flags for each skill. Flags are leads, not verdicts.
   `culled-but-live` means the repo dropped it but the machine still loads it:
   `chezmoi apply` does not delete live copies.
2. Check that zero uses means unused. The output prints when each harness's
   history starts. A skill newer than that, one run by a timer or another
   script, or one reached through a slash alias can be live at zero.
   Search for callers: `grep -rn "<name>" ~/linux-config --include=*.md
   --include=*.fish --include=*.tmpl --exclude-dir=.git`.
3. Read the body of every skill you may cut or edit. Ask what it holds that a
   capable model lacks:
   private paths or preferences, a tested script, a hard-won failure, a gate it
   would skip, an exact output contract. General craft advice is not on the
   list, and high use does not redeem it: a broad trigger inflates the count.
4. When reading does not settle it, test it. Give a fresh agent one real task
   with the skill and another the same task without it, then compare the
   outputs. No visible difference means cull.
5. Give one verdict each, with its reason:

   | Verdict | When | Action |
   | --- | --- | --- |
   | KEEP | Real value, fair price | None |
   | IMPROVE | Real value under filler, stale facts or a vague trigger | Edit through the gate |
   | MERGE | Two skills, one job | Move the unique lines to the survivor, archive the other |
   | CULL | No value, or its job is gone | Archive |

   Stale facts alone mean IMPROVE: if the job still exists, correct the fact.

6. Apply. Repair callers and aliases first, then run
   `~/scripts/skill-audit archive NAME... --apply`. `restore` undoes it. For a
   repo skill, `git rm` the source first, or the next apply brings it back. For
   a plugin, disable the whole plugin in `~/.claude/settings.json` and
   `dot_claude/settings.json`, and drop it from
   `scripts/executable_claude-plugins-sync`; its files are updated upstream.
   Ask before culling a skill the user explicitly chose to keep.
7. Rerun step 1. Report skills and listing tokens before and after, then a table
   of what remains grouped by job, and name anything you left undecided.

## Improving a skill

Put trigger words in the description and procedure in the body. Keep safety,
authorization and privacy lines even with no recorded use. Move a branch most
runs skip into `references/`, linked with the condition for reading it. Recheck
facts that age: model names, paths, flags, tool names.

[techniques.md](references/techniques.md) has measured examples and known
mistakes; read it before a large trimming pass.

## Admission gate

Applies before adding or changing a repo skill or an AGENTS.md rule.

1. Search [vetted skills](references/vetted-skills.md) by name and job. A live
   overlap is DENY or MERGE. Bringing back a culled skill needs new evidence
   that answers the cull reason. Cite the 2-3 closest entries.
2. Score value 0-5 from real use, uniqueness 0-2 against what is installed.
   Cost = description bytes/4 + body bytes/40, which assumes the body loads in
   one session of ten. Score = (2 x value + uniqueness) / (cost/100).
3. PASS needs value >= 2, uniqueness >= 1, score >= 1, and a description that
   opens with its trigger. The user can overrule the cutoff: record the
   exception and keep the honest score.
4. Record the verdict in `docs/skill-admissions.md` before adding, and refresh
   byte counts there after edits. Update `vetted-skills.md` in the same commit.
   Keep old entries, including culls and their reasons.
5. Freeze routing cases before editing a description. Never change a case to
   make an edit pass.

Compare these against their output from before the edit, since older failures
may already be present:

    python3 -m unittest discover -s tests -p test_skill_admissions.py
    scripts/trigger-eval --check
    scripts/trim-benchmark --check
    scripts/sync-vetted-skills --check

These count bytes and match words. They do not show that a skill helps; only
step 4 of the audit does.
