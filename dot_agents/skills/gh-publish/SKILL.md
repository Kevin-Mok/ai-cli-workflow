---
name: gh-publish
description: Use when making a repository look impressive on GitHub: launch-ready README, catchy About description, precise topics, real screenshots, social preview, badges, homepage and release surface. Also audits an existing README for truth and presentation. Not for deploying the app or building a marketing site.
---

# GitHub publish

Turn a repository into something worth starring on first scroll. One workflow
covers the public GitHub surfaces: README, About, topics, social preview,
homepage and release. Every sentence must survive a stranger clicking through.

## Start

1. Confirm repo identity, owner, visibility and audience:
   `gh repo view --json nameWithOwner,visibility,description,repositoryTopics,homepageUrl,url`.
   Ask when the target repo, visibility or audience is ambiguous.
2. Read tracked evidence: root `README.md`, manifests, scripts, docs, `--help`
   output and existing `assets/`. Prefer tracked files over memory.
3. Run the repo's privacy gate before making anything public or capturing images:
   no tokens, keys, `.env` files, emails, private URLs, internal paths, customer
   data or unrelated private work in the README, images or topics.
4. Decide which surfaces the repo can honestly support. A backend with no visible
   output gets no screenshots, not a fabricated one.

## README as the landing page

Default order unless the user asks for operator-first:

1. Title, one-line pitch, hero image.
2. Hook: at least two sentences (about 35+ words) answering what this is, who
   benefits and why it matters. Specific beats clever.
3. Proof next to the claim: screenshot, recording or terminal capture.
4. Quickstart with only commands you actually ran or verified against `--help`.
5. What it does and how it works.
6. Tech stack and why each layer was chosen.
7. Configuration, flags, limits and known risks.
8. License.

Rules:

- The first screen must answer "what is this and why care" before install steps.
- Badges only for live signal: CI status, latest release, license. Skip vanity
  star, visitor and "made with" badges.
- One image per claim, 2-3 total, strongest first. Follow
  `references/screenshots.md`; never mock or retouch product state.
- Relative, tracked image paths with real alt text. No leading `/` or absolute paths.
- Add a table of contents only when the README is genuinely long.
- Inline links, no detached footnote blocks.
- Preserve unrelated user edits; touch only the presentation work.

Full readiness gate: `references/readme-contract.md`.

## Catchy About

The About line is a search result, a share card and a first impression at once.

- GitHub limit is 350 characters; aim for 60-140. One line works.
- Formula: verb + concrete object + distinct outcome, for a named user.
  Bad: "A modern, blazingly fast tool for managing your dotfiles seamlessly."
  Good: "One command turns a fresh Arch box into my full desktop: dotfiles,
  terminal, editor and AI tooling."
  Bad: "AI-powered workflow automation platform."
  Good: "My AI CLI workflow: shared instructions, skills and gates across Codex,
  Claude Code and OpenCode."
- Specific nouns beat adjectives. One differentiator. Numbers only when true.
- Ban unless literally true: "blazingly fast", "next-gen", "seamless",
  "empowers", "leverages", "game-changing", "revolutionary", "AI-powered".
- Draft three candidates, choose one, and set it after ownership is clear:
  `gh repo edit --description "..."` then verify
  `gh repo view --json description`.

## Topics

- 8-12 precise, lowercase, hyphenated. Mix language, domain, technique, platform,
  integration and outcome; all must be true of the repo.
- No jokes, unrelated trending tags, duplicate near-synonyms or spaces.
- Read existing topics first:
  `gh api repos/{owner}/{repo}/topics --jq '.names[]'`.
- Add and remove deliberately:
  `gh repo edit --add-topic dotfiles --add-topic chezmoi --remove-topic wrong`.
- Verify the final list from the API, not from memory.

## Social preview

GitHub has no API for the repository social preview image, so this surface is a
generated asset plus a manual handoff.

- Produce a 1280x640 PNG under 1 MB that still reads at 400 px wide: repo name,
  the one-line pitch and the strongest real visual. Large text, no tiny details.
- Store it at `assets/social-preview.png` (or `.github/social-preview.png`) and
  verify dimensions before handing it over.
- Print the exact path and the manual steps: repository Settings, General,
  Social preview, Edit, Upload. Do not report it as live until the user confirms.
- Capture or compose from real product state. A designed title card may use the
  repo's own typography, colors and logo; never fake a product screenshot.

## Homepage and release

- Set a homepage only when a public demo works right now: check it answers with
  200 and real content. Then `gh repo edit --homepage https://...` and verify
  `homepageUrl`.
- Create a release only when requested or when the repo has a real first version.
  Tag from the manifest version, then write notes: what it does, how to install,
  known limits. Use `gh release create`.
- Never change visibility, archive the repo or delete topics as a side effect of
  presentation work without explicit confirmation.

## Verify and report

- Run `scripts/readme` where installed, then confirm every image path exists,
  every link resolves and documented commands still run.
- Confirm the live metadata:
  `gh repo view --json description,repositoryTopics,homepageUrl,visibility`.
- Report, in this order: changed files; the chosen About plus alternates; topics
  added and removed; assets created; surfaces set by CLI; manual steps left; the
  exact commands used as evidence.
- Commit and push only through the repo's normal delivery authorization; this
  skill never publishes on its own.
