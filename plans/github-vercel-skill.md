# GitHub-backed Vercel skill

Save a reusable workflow for publishing a local web app to GitHub, linking the
production branch to Vercel, and proving that a pushed commit reached the
requested URL.

## Scope and decisions

The request names linux-config as the skill source. Existing commit skills own
local commit hygiene and Vercel performance guidance owns frontend quality.
This skill owns provisioning and deployment verification. It does not contain
project-specific account identifiers. The dirty worktree was captured before
editing, and pre-existing content was preserved.

## Checklist

- [x] Check for overlap in the skill inventory and freeze the publishing prompt.
- [x] Price the skill and confirm that existing lexical results do not regress.
- [x] Record admission, publish the local skill source and update calibration.
- [ ] Validate admissions, routing and installation.

## Verification and rollback

Run the skill-admission unit tests, trigger proxy and vetted-skills audit. Check
the installed SKILL.md against the canonical source. Baseline inventory had four
independent installed-skill drift reports. Rollback removes only the skill, its
catalog and admission rows, and derivative baseline, restoring the prior pointer.
