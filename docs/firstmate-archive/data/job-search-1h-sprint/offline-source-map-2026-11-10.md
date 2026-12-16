# Offline source map — 2026-11-10

Private working note for the OpenClaw offline milestone. Portfolio source was read-only; no portfolio files changed.

## Canonical source contract

- `lib/resume-data.ts`: exports `ResumeProject`, `WorkExperience`, `Education`, `ContactInfo`, `Resume`, `ResumeSectionTitles`, `ResumeVariantId`, `ResumeVariantDefinition`; `Resume` has projects, experience, skills, education, contact. `ResumeVariantDefinition` adds agenticEngineering, otherExperience and title, sectionTitles, summary/showSummary, skills formatting, references, and primarySectionOrder.
- `web-dev` is explicitly the existing “Web Development” variant. It uses Projects title “Web Dev Projects”, full experience/project/skills/education structure. Variant content is represented in `lib/resume-master-variants.mjs` imported by `resume-data.ts`; `resume-data.ts` itself provides the public types and variant indexing.
- `lib/resume-master-all-variants.md` § “02. Web Development (`web-dev`)” gives canonical copy and section order: contact/header, summary, Experience (Nomar and Red Hat), Projects (Toronto Zoo Blog and Portfolio and Resume Pipeline), Skills, Education. Treat this as layout/content baseline, not approval evidence.

## Approval/provenance rules

- `docs/prompts/gpt-bullet-bank.md` explicitly labels approved candidate bullets with stable `Rxxx-Bxx` IDs. Only these IDs qualify as approved contribution claims. Each bank entry has project purpose, contribution dates, technologies, contribution-context caveat, bullet wording and evidence.
- The `SRC-*` entries in the master source registry explicitly say “Retained reference statement; not an approved bank candidate.” They cannot be promoted into approved bank bullets. Do not use unapproved Red Hat, marketplace, AWS practice, legacy projects or other source-only statements as approved claims.
- Web-dev-bank matches: Nomar experience maps to approved `R079` candidates (membership pricing, typed configuration, responsive nav). Portfolio/resume pipeline maps to `R085-B01`–`B04` and `B09`–`B10` where semantically relevant. Toronto Zoo Blog statements map to `R127` candidates where matching approved wording exists. Bank IDs are the approval source; master SRC IDs remain provenance/hold metadata.
- Complete full profile uses approved bank text as claim source and can include candidate identity/contact/education/skills from the portfolio source with provenance. Do not infer that every source bullet selected for the rendered public `web-dev` variant is approved.

## Rendering constraints

- `docs/resume/resume-generation-spec.md`: single-page output; preserve minimum top/bottom whitespace from web-dev baseline (1pt tolerance); preserve bold emphasis; local Computer Modern font assets only; dense but legible spacing. It documents validation/calibration commands and variant-specific bottom ceiling.
- `docs/resume/resume-layout-baseline.json`: normalized ratio enforcement; one-point tolerance; baseline legacy PDF is A3 while generated output is US Letter.
- `app/styles/03-fonts.css`: local Computer Modern Serif regular/bold/italic/bold-italic `@font-face` mappings from `public/fonts/cmu/cmunrm.woff`, `cmunbx.woff`, `cmunti.woff`, `cmunbi.woff`.
- `app/styles/13-resume-latex.css`: resume typography and print variables, including print scale/leading/top offset and minimum section/entry/subtitle/bullet gaps; inspect this source for the complete CSS behavior.

## Local instructions

- OpenClaw worktree has `openclaw-workspace/AGENTS.md`; no root AGENTS, override, or `.agent/PLANS.md` was found in the OpenClaw worktree.
- Portfolio root has `AGENTS.md` and `.agent/PLANS.md`; no root `AGENTS.override.local.md` was found. Nested AGENTS files exist under `.worktrees/*`, not applicable to the portfolio root checkout sources used here.
