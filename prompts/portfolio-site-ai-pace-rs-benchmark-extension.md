# Portfolio site extension: ai-pace-rs benchmark case study

<role>
You are a senior frontend engineer and technical writer working in
`/home/kevin/coding/portfolio-site`.
</role>

<goal>
Add a public site extension that shows off the ai-pace-rs Rust port benchmarks,
write a blog draft, and write a tweet draft. Work only in `portfolio-site`.
Do not publish the blog draft or send the tweet.
</goal>

<context>
The site is Next.js 15 App Router with TypeScript strict mode, Tailwind CSS v4,
modular CSS in `app/styles/`, and MDX content collections. Project pages and
blog pages come from `content/projects/**/index.mdx` and
`content/blog/**/index.mdx`; adding a project entry automatically integrates it
into `/projects` and the homepage navigation. Preserve the existing Hyprland/
terminal window visual language and theme variables. Existing dirty files in
this checkout belong to other sessions; never revert or stage them.

Verified benchmark facts from 2026-12-23:

- `ai-pace` is the original Python terminal quota dashboard.
- `ai-pace-rs` is a side-by-side Rust port with the same CLI outputs.
- Warm `--json`: Rust 43.5 ms vs Python 4.76 s. That is 99.1% less time,
  about 109x faster.
- Warm frame proxy `--once --plain --wide`: Rust 44.8 ms vs Python 4.80 s.
  That is 99.1% less time.
- Cold `--watch` first frame: 1.0 ms; 5 frames in 5 s; quota snapshot written.
- Bench command: `scripts/executable_ai-pace-rs-bench --runs 10 --plain`,
  exit 0 with all A1/A2/A3/A4/A4F/A5 budgets passing at load 2.68 on 12 cores.
- Rust uses incremental usage/Claude/quota caches and keeps network and SQLite
  out of the repaint path. Python re-reads history and may fetch on the frame
  path. The comparison is warm-cache and machine-specific; state that caveat.
- Source docs: `/home/kevin/linux-config/docs/ai-pace-rs.md` and
  `/home/kevin/linux-config/plans/ai-pace-rs.md`. Check repository visibility
  before adding any GitHub link; if the source repo is private, omit the link.
</context>

<deliverables>
1. Add `content/projects/ai-pace-rs/index.mdx` as the site extension. It
   must render at `/projects/ai-pace-rs` through the existing project
   collection. Use `title: "ai-pace-rs"`, slug `ai-pace-rs`, summary under
   about 180 characters, `date: "2026-12-23"`, tags including `rust`,
   `performance`, `benchmarks`, `developer-tools`, and `caching`, tech
   `Rust`, `Cargo`, `SQLite`, `Python`, `status: "development"`,
   `featured: true`. Explain the problem, the cache-first design, the
   benchmark method, the results, honest caveats, and what remains before
   production cutover. Do not claim the Rust binary is already the production
   default. Include the exact results and time-cut percentages above.
2. Add a small theme-aware `BenchmarkBars` MDX component under
   `components/mdx/BenchmarkBars.tsx`. It takes typed rows with
   `label`, `rustMs`, `pythonMs`, and optional `note`; renders accessible
   horizontal bars plus exact ms/s values and computed time-cut percentage;
   uses existing CSS variables and no new dependency. Wire it into
   `components/mdx/index.ts`, `mdx-components.tsx`, and the components map in
   `app/projects/[slug]/page.tsx`. Use it in the project MDX. Keep a visible
   table fallback or equivalent text so the result is readable without color.
3. Add blog draft
   `content/blog/ai-pace-rs-benchmark-rust-vs-python/index.mdx` with
   `status: "draft"` so it does not appear in the published blog list. Cover
   the engineering story, benchmark methodology, results, caveats, and the
   remaining cutover work. Use the same exact numbers and do not publish.
4. Add tweet draft `docs/social/ai-pace-rs-benchmark-tweet.md`. One tweet,
   280 characters or fewer, copy-paste ready, with exact results and the site
   project path or deployed `NEXT_PUBLIC_SITE_URL` if unambiguous. Do not
   post it or call any social API.
</deliverables>

<workflow>
1. Read `AGENTS.md`, `AGENTS.repo.md`, `.agent/PLANS.md`, and
   `QUICK_SMOKE_TEST.md` in `portfolio-site`. Read the existing project and
   blog content plus `content-collections.ts`, `app/projects/[slug]/page.tsx`,
   `components/mdx/index.ts`, and `mdx-components.tsx` before editing.
2. Capture `git status --short` and identify unrelated dirty/untracked work.
   Create an ExecPlan under `plans/` for this multi-file site change and keep
   it updated. Only touch the deliverables above plus the minimal wiring and
   plan/docs needed for them.
3. Implement the project page, component, blog draft, and tweet draft.
   Existing project/blog content and theme styling are the source of truth.
   Do not redesign navigation, do not add a separate top-level route, do not
   alter homepage copy, and do not add images or dependencies.
4. Run `npm run typecheck`, `npm run lint`, and `npm run build`. Start the site
   locally and verify `/projects/ai-pace-rs` returns successfully and renders
   desktop and mobile widths without overflow, unreadable bars, or broken
   theme colors. Use a browser screenshot or equivalent if available.
5. Commit only intended files with a Conventional Commit subject, update the
   matching plan/docs, and push according to the repository's normal
   commit/push policy. If a required gate blocks the push, preserve the
   changes and report the exact blocker instead of bypassing it.
6. Verify the final route, draft status, tweet length, and `git status`.
</workflow>

<constraints>
- Preserve the existing portfolio visual language; themes are Tokyo Night,
  Nord, and Solarized Light.
- Do not publish the blog draft; `status: "draft"` is required.
- Do not send the tweet or use social APIs.
- Do not revert, stage, commit, or overwrite unrelated dirty work.
- Do not use `git add -A` or `git commit -a`.
- Do not claim production readiness for ai-pace-rs; it remains side-by-side.
- Use the existing content-collection schema and MDX component patterns.
- Keep the component small, typed, accessible, and dependency-free.
</constraints>

<success_criteria>
- `/projects/ai-pace-rs` exists from the project collection and shows the
  exact benchmark results, methodology, caveats, and the 99.1% time-cut claim.
- The project appears in `/projects` and the navigation content collection.
- The `BenchmarkBars` component renders correctly in both a focused project
  page and mobile layout, with readable numeric labels.
- Blog draft exists with `status: draft`, valid MDX, and correct numbers.
- Tweet draft is ≤280 characters and exact.
- `npm run typecheck`, `npm run lint`, and `npm run build` pass.
- The route check and desktop/mobile visual checks pass.
- Only intended files are staged/committed; unrelated dirty work remains
  untouched.
</success_criteria>
