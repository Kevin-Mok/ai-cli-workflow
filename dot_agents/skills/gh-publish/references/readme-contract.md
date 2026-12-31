# Public README Contract

Use this file to decide whether the root `README.md` is ready for a public GitHub
first impression. Compare its claims with tracked files and real command output,
check coverage and opening structure, then decide the repair.

## Scope

- Only the repository root `README.md`.
- Ground every requirement in tracked repo evidence, not memory or ambition.
- The reader is a stranger deciding in seconds whether to read, star or install.

## Hard Rules

- Never invent commands, flags, prerequisites, setup steps, capabilities, metrics,
  benchmark numbers or screenshots.
- Verify flags from local `--help`, usage output or the script source before
  documenting them.
- Document only commands a reader will actually run.
- If a command has no meaningful options, say that plainly instead of padding.
- A screenshot that does not exist on disk is worse than no screenshot.

## Required Coverage

1. A substantive hook: two sentences or a paragraph of about 35+ words explaining
   what the repo is, who should care and why it is worth reading.
2. Install or bootstrap from a checked-out source.
3. Day-to-day use.
4. Core options for every entrypoint the README tells readers to run.
5. A repo-based "Tech Stack And Why Chosen" section with one rationale per layer.
6. Value consolidated near the top, not scattered across distant sections.
7. Real screenshots when a visible surface exists: one hero minimum, 2-3 preferred,
   stored under `assets/` and referenced relatively.

## Opening Hierarchy

Before setup-heavy sections or the first major command block, surface proof that
the repo is worth attention:

- title and one-line pitch,
- the hook,
- the hero image when a surface exists,
- `Tech Stack And Why Chosen`.

Fail the gate when:

- `Quick Start`, `Install`, `Setup`, `How to run` or a major command block appears
  before the hook and stack rationale, unless operator-first order was requested.
- The hook could describe any project with a find-and-replace.
- The strongest proof is buried in a feature list.
- A feature/browse section is used as a substitute for positioning.
- Command-heavy content or a wall of badges precedes evidence.

## Narrative Invariants

- Keep the hero workflow image near the top and proof images beside the claim they
  support.
- A long README gets a table of contents; a short one does not.
- Every embedded image resolves to a tracked file; every link resolves.
- A visible web UI, TUI, CLI workflow or desktop surface without a screenshot is
  stale, unless capture is genuinely unavailable. Report why instead of faking it.
- Keep a single terminal `license` section rather than scattered license notes.
- A skill or tooling catalog keeps
  representative examples from every skill category, with the full inventory
  linked instead of pasted.
- Prefer inline relative links over a detached footnote block.
- When documenting a wrapper, explain both its behavior and
  how the underlying tool is obtained.

## Tech Stack Rules

Derive the stack from the repository, not from generic templates. For each real
layer, give concrete evidence and one short rationale tied to reproducibility,
leverage, verification or ergonomics. Omit layers the repo does not use.

## Outcome States

- `pass_no_change`: accurate, illustrated where possible, and ready to publish.
- `update_in_same_change`: a safe presentation repair belongs in this change.
- `blocked`: the repair cannot safely enter this scope; report it and continue.
