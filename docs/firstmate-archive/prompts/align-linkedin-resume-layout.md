# Align LinkedIn resumes with the canonical portfolio layout

Correct the resume presentation reported in OpenClaw PR #1: the supplied PDFs look too sparse and differently spaced from the portfolio resumes. Diagnose content differences separately from layout differences, then make the smallest correction through the authorized delivery path.

## Inputs and current state

- OpenClaw checkout: /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/openclaw-7c41c4/2/openclaw
- PR: https://github.com/Kevin-Mok/openclaw/pull/1. Last verified pushed head: 7192d8d0b3a0c7374e6cd179d101896bb511ff03. Its existing no-mistakes run is waiting for CI; reconcile current head and custody before any mutation.
- Read-only portfolio: /home/kevin/coding/portfolio-site
- Primary reference: public/resume/kevin-mok-resume-web-dev.pdf in that portfolio. Use its current Letter layout, not an A3 variant or unnormalized legacy baseline.
- Preserved input directory: /home/kevin/coding/firstmate/data/job-search-1h-sprint/resume-layout-prompt-2026-11-10. Read pr1-support-fixture.png, pr1-developer-fixture.png, reference-web-dev.pdf, reference-metrics.json and comparison-observations.json.

The two supplied PR screenshots contain synthetic Alex Example data. Keep them distinct from the private real-profile controls. Reference text bounds measured 32.25–579.75pt horizontally and 33.72pt bottom whitespace; the private controls measured 14.25–597.75pt and 163.47pt respectively. Both are Letter. These are unmatched-content observations, not proof of cause or measurements of the public screenshots. The reference includes an intro and bullets currently held from approval; do not restore them merely to fill space.

## Diagnose before editing

1. Read applicable repository instructions and the existing task handoff. Inspect OpenClaw src/core/resume-profile.ts, src/core/job-resume.ts, scripts/linkedin-demo.mjs and their renderer/profile/workflow tests.
2. Trace the canonical markup and effective print styles using portfolio app/styles/03-fonts.css, app/styles/13-resume-latex.css, docs/resume/resume-generation-spec.md, docs/resume/resume-layout-baseline.json and scripts/lib/pdf-layout-metrics.mjs. Loading the same stylesheet alone does not establish equivalent rendering.
3. Compare the same approved content through both rendering paths where feasible, using disposable outputs and read-only source access. Otherwise state that limitation and compare shared text/geometry without claiming content parity. Separate fixture sparsity, omitted held content, wrapper width/padding, inheritance, wrapping and vertical rhythm; change one condition at a time to test the leading explanation.
4. Measure page boxes, embedded CMU faces, horizontal text bounds, heading/body sizes, line and section gaps, bullet indentation and last text baseline using pdfinfo, pdffonts and pdftotext -bbox-layout. Render both at the same DPI and inspect the actual PNGs. Record a defining failing layout assertion or faithful reproducer before fixing.

## Correct and verify

Match canonical margins, content width, typography, wrapping and spacing with the minimum adapter or fixture correction. If the PR evidence is an undersized synthetic fixture, use a representative clearly synthetic fixture for public layout evidence; keep real-profile artifacts private. Do not add filler, invent claims, unlock held statements, or stretch/compress content just to hit a page-fill percentage.

Use existing layout measurements and justified rounding tolerances. A minimum-whitespace gate can pass an excessively empty page; it does not prove density parity. Document any residual whitespace explained by genuinely missing approved content instead of hiding it.

Verify both supplied job targets, a complete approved profile, a matched-content control and a long-title/wrapping case. Preserve one-page Letter, local regular/bold CMU, readable spacing, complete required text, escaping, valid links and no clipping. Run focused regressions and the relevant broader checks through the selected pipeline, respecting each phase's test limits.

Produce fresh artifacts in an isolated output namespace. Inspect the exact new PNGs before approving their PDF hashes, attach those exact bytes to the original fixture threads for that run, and verify separate-process replay. Preserve old inputs, approvals, receipts and fix commits; never reuse an old visual approval for changed PDF bytes.

## Boundaries and report

Use Codex only. Preserve active pipeline ownership; no hand edits on a pipeline-owned branch, abort/restart workaround, history rewrite, direct push, merge or gate waiver. Keep the portfolio read-only; do not run its build, generation or calibration commands or alter its baselines. No new renderer/framework, CI setup, live account connections/messages, applications, scraping or workflow model dispatch.

Return the evidenced cause, the smallest change, before/after measurements, exact artifact/test results, remaining content limits and the actual publication/custody state. Update only affected documentation and PR evidence through its authorized owner; never publish private candidate data. If custody or missing approval prevents implementation, report that boundary without bypassing it.
