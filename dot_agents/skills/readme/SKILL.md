---
name: readme
description: Use only when explicitly asked for a readme audit or README screenshots.
---

# Readme

When explicitly requested, keep the root `README.md` aligned with the repository
and visually convincing. Focus on truthfulness, recruiter-first information
hierarchy, runnable onboarding, repo-based tech-stack explanation, a consolidated
recruiter-facing hook, and real screenshots of the product. Read the contract,
compare README claims with the actual files and commands, repair or report each
gap, and capture the images that sell the repo.

## Quick Start

1. Read `references/readme-contract.md`.
2. Inspect the root `README.md` and the files the current change touches.
3. Verify whether the README still matches the repository and recruiter-readability bar.
4. Capture 2-3 real screenshots when the repo has a visible surface
   (`references/screenshots.md`).
5. If any issue is fixable now, return `update_in_same_change` and include safe README repairs in the matching commit.
6. Return `blocked` only for the README repair when it cannot safely be included; report the finding and continue eligible commits.

## Outcome States

- `pass_no_change`: README is accurate, illustrated where the repo has a surface, and passes the recruiter-first gate.
- `update_in_same_change`: README can be made compliant in the same change and must be edited alongside the scope change.
- `blocked`: the README repair cannot safely enter scope; report it while continuing eligible commits.

A repo with no capturable surface keeps `pass_no_change` and reports
`capture: unavailable (<reason>)`. A repo with a surface and no screenshots
reports `capture: missing` and returns `update_in_same_change`.

## Workflow

1. Determine whether the gate applies.
   - Run only on explicit user request; README edits, public-interface changes, commits and pushes do not trigger this skill automatically.
   - Resolve skill metadata from repo-local `dot_agents/skills/readme`, then repo-local `.agents/skills/readme`, then `$HOME/.agents/skills/readme` (or `README_SKILL_DIR` when explicitly set).
2. Ground every README claim in repo evidence.
   - Read the relevant config, skills, scripts, docs, and existing README sections.
   - Prefer tracked files over memory.
3. Audit the front-of-file hierarchy before checking coverage.
   - Default to a recruiter-first structure unless the user explicitly asks for a different order.
   - Require a substantive opening hook: at least two sentences (or short paragraph), and at least ~35 words.
   - The opening must explicitly answer: What is this repo, who benefits, and why it matters.
   - Recruiter-facing value should be consolidated near the top and not repeatedly scattered across distant sections.
   - Surface proof early: the hero screenshot, the opening hook, and `Tech Stack And Why Chosen` should appear before setup-heavy sections.
   - Move `Quick Start`, `How to run`, dense command blocks, and other setup-heavy content later by default.
   - If the README has top-level `Quick Start`, `Install`, `Setup`, `How to run`, or a major fenced code block before the hero, the opening hook, and `Tech Stack And Why Chosen`, the README is stale unless operator-first ordering was explicitly requested.
   - Treat these as stale even if technically correct:
     - generic one-line intros
     - recruiter-facing value duplicated in multiple distant sections
     - stack rationale buried below setup blocks
     - a feature/browse section used as the opening hook substitute
     - a text-only README for a repo with a visible UI, TUI or desktop surface
4. Capture or verify screenshots before reporting on them.
   - Follow `references/screenshots.md`: capture real states, prefer 2-3, keep one hero plus proof.
   - Never fabricate, mock up, or retouch product state; never capture secrets or private data.
   - Store images as `assets/<kebab-name>.<ext>` and reference them relatively.
   - Report `capture: unavailable (<reason>)` when no surface can be reached; never invent one.
5. Check required coverage from `references/readme-contract.md`.
   - install/bootstrap
   - day-to-day use
   - core command flags or options for README-documented entrypoints
   - repo-based tech stack and rationale
   - recruiter-facing value consolidated into the opening hook
   - real screenshot proof when a surface exists
6. Verify commands and flags before documenting them.
   - Use local `--help`, usage output, or script source.
   - If a command has no meaningful flags to explain, state that directly in the README.
7. Keep the tech stack section grounded in the repo.
   - Center it on repo-evidenced layers: `chezmoi`, Codex CLI/config, AGENTS chain, local skills, Graphiti MCP/Neo4j, terminal tooling, and Python/Bash automation.
   - Pair each layer with one concise "why chosen" rationale.
8. Choose the final outcome state:
   - `pass_no_change`: no issues and capture not missing.
   - `update_in_same_change`: any fixable README issue is present.
   - `blocked`: README repair cannot safely enter this scope; continue other eligible commits.

## Default Order

Prefer this order unless the user explicitly asks for another order:

1. Title, hero screenshot, plus longer opening hook
2. `Tech Stack And Why Chosen`
3. Optional architecture/implementation snapshot
4. Proof screenshots next to the workflow they illustrate
5. Install, bootstrap, day-to-day commands, and deeper operator docs

## Commit Flow Rules

- This audit is manual-only; commit and push workflows do not require it.
- Never fabricate recruiter copy, installation steps, tech-stack claims, CLI flags, or screenshots.
- If `README.md` contains unrelated dirty work, include only safely separable in-scope repairs. Report any remaining README conflict without blocking other eligible work.

## Output Contract

When the state is not `pass_no_change`, list each issue as:
- `coverage`, `hierarchy`, or `capture`
- the specific stale section/claim or missing image
- line/evidence that triggered the mismatch
