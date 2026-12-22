---
name: brand-system-designer
description: Use for logo design, brand identity, color palette, typography pairing, SVG logo, favicon, Open Graph assets or a brand guide for a product or repo. Not for general UI implementation.
---

# Brand System Designer

Create a reusable brand identity inside a repository. Without this skill an
agent tends to draw one logo and stop; the value here is three real options,
a small-size check, and files developers can use.

1. Read existing brand files first: logo, favicon, metadata, Open Graph images,
   CSS variables, Tailwind config. Refine an established brand; do not replace
   it without writing down why.
2. Summarize the brief in 5-10 bullets: personality, audience, constraints,
   tone, deliverables. Do not invent facts about the company or audience.
3. Propose three directions that differ in concept, not in styling. Give each a
   name, one-sentence concept, fit, risk, color, type and mark. Avoid symbols
   that are already overused or close to a famous logo.
4. Pick the strongest and build it, unless the user wants several built. Score
   candidates with [the logo rubric](references/logo-evaluation-rubric.md).
5. Write the files, following the repo's own paths where it has them. Start
   from the templates in `assets/`:
   - `public/brand/logo-primary.svg`, `public/brand/logo-mark.svg`, `public/favicon.svg`
   - `docs/brand/brand-tokens.json`: each color with hex and role, light and dark
   - `docs/brand/brand-guide.md`: usage, clear space, minimum sizes, palette,
     type, tone keywords, do and don't
   - An Open Graph card when the site needs one
6. Render the mark at 16 px and 32 px and in one color, and look at it. Check
   text contrast. Finish with [the checklist](references/brand-checklist.md).
7. Report the chosen direction and why, the files written, and open questions.
