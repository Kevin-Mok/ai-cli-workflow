# Job-search prompt loop

Compile four reusable prompts and a workflow graph from the supplied plan. Inspect the local sources, write the prompt handoffs, then validate the saved artifacts. This task authors instructions; it does not run repository research, connect services, generate résumés, or submit applications.

## Scope and authority

- User intent: Grok discovers repositories through X; GPT researches independently; GPT reconciles both reports against OpenClaw; local Codex tailors a résumé for every eligible job.
- Save the four compiled prompts and their attachment checklists in `prompts/`. Add a workflow guide there and a local rendered graph under `.lavish/job-search-workflow/`.
- Preserve initial untracked work: `.cache/`, three existing `docs/` guides/handoffs, `docs/postmortem/`, and `prompts/chartclutch-drawing-suite.md`.
- No commit, push, external message, service configuration, or changes to OpenClaw/portfolio sources are authorized by this artifact-writing task.
- Ruling: use the current checkout for the explicitly requested local artifacts; do not touch shared Firstmate tooling while the existing worker is present. No runtime or public interface changes.
- `.agent/PLANS.md` is absent in this checkout; this document records the decision-complete plan locally.

## Atomic work

- [x] Inspect source paths and existing prompt names with a read-only search agent; read the relevant source documents directly.
- [x] Establish prompt evaluation cases and compatible handoffs before drafting.
- [x] Write four compiled prompts with attachment checklists and evidence requirements.
- [x] Save the workflow guide and rendered graph, including retry and manual-submission boundaries.
- [x] Check paths, handoff consistency, coverage, and rendered layout; review against the supplied plan.
- [x] Prepare delivery links and distinguish artifact checks from unexecuted live work.

## Source findings

- OpenClaw README and architecture describe fixture ingestion, normalization, deduplication, eligibility, SQLite state, résumé routing, Discord projections, and browser-backed Indeed code. Its separate X news feature is outside this job-search loop.
- Gmail Pub/Sub and parts of the Discord/gateway path are scaffolded or not live-tested. Authenticated LinkedIn job discovery is unproven in the inspected source. Future executors must re-check current source and primary documentation.
- Portfolio layout is owned by `docs/resume/resume-generation-spec.md`, `app/styles/13-resume-latex.css`, and `app/styles/03-fonts.css`. Existing commands include build, calibration, layout verification, and PDF validation. Validators enumerate canonical variants: a new job PDF must be explicitly covered.

## Interfaces and decisions

- Research reports share a repository assessment table but must be researched independently before synthesis. Each observation has a source, date, and verification level.
- Synthesis owns the concrete eligibility, scoring, canonical job identity, Discord delivery, and retry contracts. A low fit score must never silently remove an otherwise eligible job from tailoring.
- Initial Discord alert precedes fit scoring. The score, evidence, résumé, validation, and outcome stay associated with the same canonical job thread.
- Codex receives a job description and fit report with eligibility, job ID, thread reference, and output destination. Missing facts produce an explicit blocked record rather than a fabricated résumé or silent skip.
- Ruling: do not invent a second persistence service or replacement PDF renderer; ask synthesis to reuse existing mechanisms and add only demonstrated missing pieces.

## Evaluation and verification

Prepared cases: happy path; missing attachment; unlicensed/stale repository; conflicting reports; duplicate lead; uncertain eligibility; eligible low-score support role; expired browser session; restart after alert or PDF upload; invalid new PDF; unsupported project claim. Reserve a missing-canonical-variant case for final review.

Checks to record: file existence and link resolution; all requested attachments; graph node/edge parity with supplied flow; manual content review; narrow/light/dark browser rendering; fresh independent artifact review. No model-output A/B comparison or live integration claim without actually executing it.

## Risks and rollback

- Prompts can constrain future work but cannot prove vendor availability, access permissions, delivery, or PDF quality. These need later execution evidence.
- Every eligible job requires a résumé, increasing compute and review volume. Retry design must avoid repeated work without introducing score-based filtering.
- Rollback: remove only the newly authored files named by this task; preserve all initial untracked material and operational fleet state.

## Progress and review notes

- Initial `git status --short` captured before writing. Source mapping completed; no naming collisions for the selected filenames.
- Fresh static verification passed: four prompt checklists and absolute paths; guide/plan links; all four embedded prompt copies; unique HTML IDs; graph parity (11 nodes and 11 edges); all four existing portfolio gate names.
- Fresh independent evidence review: 12 claims verified, no prompt-contract defects; its one outstanding rendering check was completed afterward in Chrome.
- Chrome verification: 1280 px desktop screenshots in dark and light themes; 390 px narrow screenshot; no SVG labels outside the viewBox; all four expanded prompt panels fit with `documentWidth=390` and panel width/scroll width both 358. Screenshots: `/tmp/job-search-workflow-dark.png`, `/tmp/job-search-workflow-light.png`, `/tmp/job-search-workflow-narrow.png` (temporary evidence).
- Local review URL: `http://127.0.0.1:4387/session/9d81ca97d78a457f`. Standalone HTML also opened successfully through Chrome's local-file view. Design reuses the existing Firstmate explainer's luxury/light theme and SVG conventions.
- Initial Lavish startup failed with sandbox `listen EPERM`; scoped approved launch succeeded. The incident record remains in the local operator evidence. No unrelated service was stopped.
- Incident learning: canonical ledger registered report SHA-256 `ee1edb24e6248c98c7ef59c233c27339b07c42fcb5d30fbe79484147204749c7` with an explicit no-new-learning decision (existing `ext-sandbox-loopback` covers it). Targeted `postmortem_memory.py check --postmortem ...` exited 0 with no errors, changed sources, missing sources, or unregistered aliases; prior dirty ledger records were preserved.
- No research-model execution, live integration, PDF generation, or application submission was attempted. Prepared eval cases are not observed behavioral results.
- Delivery status: artifact authoring and verification complete; local files only, no commit/push requested or performed. Existing operational worker and unrelated files were preserved.

## Follow-up: upload-ready online documents

The latest request needs the documents to use the prompts in online chats; no research or integration execution is requested. Package each online prompt together with its exact named source documents so local paths do not become missing attachments. The Codex metaprompt follows this preparation; its already compiled local template remains available.

- [x] Create one upload-ready Markdown document for Grok research, GPT research, and GPT synthesis, plus a small usage guide and combined ZIP.
- [x] Verify embedded source bytes/hashes, prompt equality, attachment coverage, and ZIP contents. Synthesis must explicitly request the two future research reports.
- [x] Prepare direct document delivery without starting research, integrations, or résumé generation.

Ruling: include the complete user-selected source documents rather than speculative summaries. The synthesis upload is large because the selected master variants and evidence bank are large. Preserve source attribution and make it explicit that code/docs are reference data, not new instructions. No changes to the existing GitHub-dark artifact palette are needed.

Verification: all three upload documents contain their exact compiled prompt and every selected complete source snapshot (2, 5, and 5 respectively). Source and package SHA-256 values match the manifest. ZIP integrity and all six archived files match disk; the Codex follow-up is byte-identical to the already compiled local metaprompt. Common API-token/private-key pattern check found no matches in the seven requested source documents; this is a narrow pattern check, not a comprehensive secret audit. No file exceeds 3 MB. Research reports remain future inputs, explicitly absent from the synthesis package. The active Lavish feedback loop was ended gracefully after the request switched to document delivery; no HTML or palette was changed.

## Updated attachment-ZIP policy

The replacement AGENTS instructions require external-model prompts to ship with a ZIP containing the compiled prompt, required files, and an upload note, under a scoped Git-ignore rule.

- [x] Preserve the already-present `/prompts/**/*.zip` rule and the three per-chat ZIPs created by the coordinating conversation.
- [x] Add exact `prompt.md` and raw `attachments/` copies while preserving every pre-existing ZIP entry; retain the complete single-file upload documents and upload notes.
- [x] Update the upload guide and combined archive; verify archive integrity, source bytes, prompt bytes, required notes, and actual Git-ignore matches.

The guide now links the individual Grok, GPT research, and GPT synthesis ZIPs. No tracked ignore configuration was edited by this follow-up. The separately requested Lavish connection test completed; its foreground listener remains attached for normal review without HTML or palette edits.

Fresh verification: all three ZIPs pass CRC integrity; each exact compiled prompt, assembled upload document, nonempty upload note, and all 2/5/5 raw source attachments match their sources/hashes. `git check-ignore -v` resolves each archive to the pre-existing scoped `/prompts/**/*.zip` rule. The combined archive contains 10 matching files, including the coordinating conversation's upload note and three individual ZIPs, and remains below 3 MB. `git diff --check` passed. No commit/push or online-model run occurred.

## Source delivery - 2026-12-03

The private repository carries the original prompts, guide and format instructions.
Local upload archives, embedded source copies, rendered review artifacts and incident evidence stay outside Git.
A fresh checkout can follow the attachment checklists without those artifacts.
