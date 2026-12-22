---
name: plan-metaprompt
description: Use for /plan-metaprompt, "plan + metaprompt", or when a rough idea or pasted AI plan needs both a repo plan and a ready-to-run worker prompt.
---

# Plan + Metaprompt

One pass from a rough idea or pasted plan to two linked files: a decision-complete plan and
the prompt its workers run.

1. Load [plan](../plan/SKILL.md) and [metaprompt](../metaprompt/SKILL.md). If either is
   missing, report it and stop. Resolve each skill's references from its own directory.
2. If the input is a pasted plan or script, test its claims on this machine first: tools,
   paths, flags, numbers, snippets. List each problem with its evidence and the fix. Workers
   repeat whatever errors reach the plan.
3. Ask only questions whose answers change scope. State the measured fact behind each one.
4. Write the plan with the `plan` card format.
5. Compile one worker prompt with the `metaprompt` workflow. Cards with the same shape share
   one template with `{{variables}}`; do not write one prompt per card.
6. Link them. The prompt names the spec and check files instead of copying them. Each card
   gives its variable values and exact launch command.

## When the two skills disagree

- Report: put metaprompt's eight sections in the plan under "Worker prompt". A card's
  done-check is the Success Criteria and its files are the External Context; do not repeat them.
- Model: the model the user names wins over the `plan` default. Never swap it silently.
- Plan mode: same as any other mode. Write `plans/<slug>.md` and `prompts/<slug>.md` in the
  owning repository and commit both (`docs(plan): add <slug>`) before handing off. When the
  active agent cannot write files, stop and ask the user to switch to an agent that can; never
  leave either file in a harness plan directory or only in chat.
- Running: this skill plans and writes. Launching workers needs the user's approval.

## Before handing off

- [ ] The `plan` self-check passes.
- [ ] Every `{{variable}}` in the prompt has a value in every card that uses it.
- [ ] Prompt, cards and launch commands name the same model, files and done-check.
