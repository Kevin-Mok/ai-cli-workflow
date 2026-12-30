---
name: gh-publish
description: Polish a GitHub repository’s README, About, topics, screenshots and release presentation. Create, update or critique its social preview image with feedback at sharing size. Excludes app deployment and marketing sites.
---

# GitHub publish

Turn a repository into something worth starring on first scroll. One workflow
covers the public GitHub surfaces: README, About, topics, social preview,
homepage and release. Every sentence must survive a stranger clicking through.

## Start

For feedback alone, inspect without editing. For image-only work, leave metadata
alone. For a full launch or link preview refresh, revise both the image and About
line as needed. Skip unrelated surfaces.

For Blood apps, default to the Bloodstack GitHub organization
(`blood-stack/<repo>`). Check that target first, even without a remote.
Resolve conflicting remotes before publishing. Never infer visibility from owner.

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

## Check the shared link

After the privacy check and before edits, run
`~/coding/blood/blink/target/blink URL --all --audit` on the public repository URL.
Check the homepage separately if in scope. Compare titles, descriptions, image
dimensions and fallback sources across platforms. Inspect the served image at
400 px. If the URL is private or unavailable, review local assets and flag the
live card as unverified.

Give the image one readable hook. Use the About line to add a concrete payoff
or proof instead of repeating the headline. GitHub generates the repository
tags. For an owned site in scope, edit the title, description and image tags
Blink identifies. After authorized live changes, rerun the same audit and report
what changed or stayed stale. Blink estimates cards. Platform caches can differ.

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

Find the current card in the requested path, repository references,
`assets/social-preview.png` or `.github/social-preview.png`. Inspect it at full
size and 400 px wide. Distinguish the tracked image from the one GitHub serves.
When updating, keep a temporary before copy and reuse the existing path.
For a new card, default to `assets/social-preview.png`.

Use the repository name, a concrete one-line benefit and the strongest current
product visual. Refresh stale captures using [screenshots](references/screenshots.md).
If there is no visible product surface, use a typographic card in the project's
own colors. Never invent UI or retouch product output.

Show the proposed image in the reply when supported. Give specific feedback
based on what survives at 400 px. Identify what works, the biggest obstacle
and a concrete adjustment. For example, if the heading reads clearly but the
demo is illegible, recapture a shorter interaction at a larger font. On an
update, apply the improvement and compare before and after at the same scale.
Check the final PNG is 1280×640, under 1 MB and free of private details.
Report what changed and any remaining tradeoff. Apply later user feedback
to this version and repeat the visual check.

A commit does not update GitHub's Social preview setting. For a new or revised
card, give the exact PNG path and the route **Settings → General → Social preview → Edit → Upload**.
Only change the live setting when authorized. Verify the saved image in
Settings or obtain user confirmation before calling it live. If saving is
uncertain, check the current state before retrying. Shared links may be cached.

### Regenerate, do not repaint

A stale card usually has stale inputs, not just a stale file. Look for the
repo's own compositor first: a script that screenshots the real page or game
with Chrome or Playwright and lays the artwork out in HTML, often
`scripts/social-preview.mjs`. Rerun it after a logo, HUD, palette or URL change.
If none exists, add one that captures the product's current state; never redraw
a screenshot by hand or with an image model. Then check the four things a
rerun can silently get wrong: the live metadata still names the old product
line, the PNG dimensions drifted from 1280 × 640, the file grew past 1 MB, and
the embedded screenshot predates the current logo or HUD. Read the card's text
back with OCR and confirm it against the page tags.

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

- For a full repository pass, run `scripts/readme` where installed. Check image
  paths, links and documented commands.
- Verify changed metadata with
  `gh repo view --json description,repositoryTopics,homepageUrl,visibility`.
- Report only applicable items in order. Include changed files, the chosen
  About and alternates, topic additions and removals, assets, live changes,
  remaining manual steps and exact verification commands.
- Commit and push only through the repo's normal delivery authorization. This
  skill never publishes on its own.
