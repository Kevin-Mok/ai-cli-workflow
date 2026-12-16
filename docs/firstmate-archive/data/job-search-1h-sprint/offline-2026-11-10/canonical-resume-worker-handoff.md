# Canonical resume renderer worker handoff

This handoff records the bounded renderer implementation, its input contract, and focused verification. The coordinator owns real candidate input assembly, workflow integration, full-suite verification, exact real PNG review, documentation and delivery.

## Scope and ownership

- Branch: `fm/job-search-1h-sprint`; repository worktree unchanged.
- Initial status before the worker's first tracked modification: only `plans/linkedin-email-discord.md` modified by coordinator.
- Worker changes: `src/core/job-resume.ts`, new `src/core/resume-profile.ts`, new synthetic `tests/resume-profile.test.ts`.
- Existing `tests/job-resume.test.ts` unchanged and passing. No files staged, committed, or removed; no worktree, account, daemon, authentication or portfolio changes.
- Existing version1 prepared input/hash shape retained. `candidate.profile` is included inside the existing candidate hash binding. Simple `{name,email}` candidates keep their previous path.

## Input contract and behavior

`ResumeCandidate` is exported from `job-resume.ts`. `CanonicalResumeProfile`, `CanonicalResumeWork`, `CanonicalResumeProject`, and `ResumeSource` are exported from `resume-profile.ts` and type re-exported from `job-resume.ts`.

Profile version1 contains baseline `{variantId:'web-dev',sources:[{path,sha256}]}`, contact phone/LinkedIn/GitHub, canonical section titles, experience/projects, optional otherExperience, skills/optional bold skills, complete education/GPA/dates and optional primary section order. Source paths are relative to the read-only portfolio, bounded, unique, and traversal-free; source hashes are checked against real files before any output directory creation. Symlink escapes and oversized/non-file source objects are rejected.

Work/project entries accept metadata plus `evidenceIds`, never raw bullet text. Every reference must exist in the explicitly approved evidence set; `SRC-` references are rejected even if supplied with an approval flag. Duplicate references across entries are rejected. Empty reference arrays retain metadata without presenting unapproved bullets. All metadata uses escaped plain text; links require absolute HTTPS without credentials. Unknown nested/profile fields and placeholders fail validation.

Canonical entries retain their original order. Exact approved claims are ranked by target-title overlap inside each entry; unrelated bank evidence is omitted. Optional selected IDs narrow bullets while retaining metadata and must belong to a canonical entry. Required PDF text includes actual visible metadata and routed claims, excluding hidden optional section titles. No generated factual claims or remote/model calls are introduced.

Canonical HTML uses the unchanged portfolio font CSS, resume CSS, `resume-variant-web-dev` class/calibration and existing one-page Letter, CMU-only embedded fonts/bold, exact-text, exact-byte, layout measurement, whitespace validation and PNG-pending gates. A short visible header target line retains exact posting title/company binding. Contact links, employer/project/evidence links, section metadata, skills and education are preserved.

## Approval boundaries

The private mapper is `/home/kevin/coding/firstmate/data/job-search-1h-sprint/offline-source-map-2026-11-10.json`. Its canonical web-dev profile has nine bank-backed bullets. Red Hat entry metadata remains visible, while `SRC-RH-01` and `SRC-RH-05` remain held outside approved evidence. The unapproved summary is held. This is intentional approval-aware content retention, not full textual parity with the baseline's two retained SRC statements and summary. The renderer accepts no direct summary field for this milestone.

## Verification evidence

1. Before implementation: `env JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/portfolio-site pnpm test tests/resume-profile.test.ts` exited1 with fourteen assertion-level expected RED failures. Exact equivalent direct-Vitest JSON/log: `canonical-profile-red.json`, `canonical-profile-red.log`; fourteen tests, zero passed, fourteen failed, no pending tests.
2. A subsequent defining optional-heading test observed expected RED (`Other roles` incorrectly required despite absent entries), then minimum fix made it pass. Profile metadata tampering also fails the existing immutable input hash before rendering.
3. Fresh GREEN: `env JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/portfolio-site pnpm exec vitest run tests/resume-profile.test.ts tests/job-resume.test.ts --reporter=json --outputFile=/home/kevin/coding/firstmate/data/job-search-1h-sprint/offline-2026-11-10/canonical-profile-green.json` exited0. Twenty tests passed across two files, zero failed, zero pending/skipped. Actual Chrome PDF generation exercised all existing PDF/layout gates. Synthetic canonical PDF text includes every contact channel, all sections, historical entry metadata, evidence-link label, full education/GPA, exact claims and target title/company. PDF bytes match the immutable snapshot/hash and PNG exists with visual review pending. HTML contains canonical variant class, links and bold; pdffonts confirms embedded CMUSerif-Bold.
4. `pnpm build` passed twice after implementation, including the final optional-heading fix. `git diff --check` passed; coordinator is editing independent modules concurrently.

An evidence-capture invocation `pnpm test ... --reporter=json --outputFile=...` unexpectedly failed before tests because pnpm consumed `--outputFile`. Canonical postmortem-memory was read; query `pnpm test Unknown option outputFile` matched `local-npm-script-option-ownership`, applicable to package-manager/application argument boundaries. Retrying via `pnpm exec vitest run` captured expected assertion RED and later all GREEN. Coordinator owns `docs/postmortem/2026-11-10-offline-verification-command-boundaries.md` and incident registration. No product validation was weakened.

## Remaining work and limitations

- Coordinator must run the full suite/build after shared interfaces settle and render the real private nine-bullet profile through actual demo/CLI, inspect each exact real PNG, then explicitly approve attachment via existing fixture flow.
- No real candidate PDFs or exact real PNGs were produced/approved by this worker. Synthetic generated artifacts are under temporary directories; only synthetic tests are tracked.
- No live Gmail/Discord sends, application, scraping or workflow model calls were exercised. Existing live readiness and no-mistakes OAuth boundaries remain unchanged.
- Current read-only config visibility: model `gpt-6.1-sol`, reasoning `xhigh`, service_tier `default`. The exposed subagent API does not independently prove this worker's effective native model/effort/serving tier or Fast routing. No setup detour was taken.

Rollback: omit `candidate.profile` to use the unchanged simple-candidate rendering path. Keep private inputs, artifact hashes, snapshots and receipts for audit. No commit or push was performed by this worker.

## Follow-up: explicit application target label

Coordinator requested an explicit `Application target:` prefix before the target title/company in the canonical header, so the target line cannot read as an employment claim. Only `src/core/resume-profile.ts` and `tests/resume-profile.test.ts` were changed for this follow-up; `job-resume.ts` is now coordinator-owned for a separate shared binding-verification correction.

An assertion against text extracted from an actual generated PDF observed expected RED for missing `Application target: Python Developer | Example Employer`. The one-line header prefix change then passed a fresh focused run of both resume suites: twenty/twenty, no failed or pending tests. Evidence files are `canonical-target-label-red.json/log` and `canonical-target-label-green.json/log`. `git diff --check` passed. No canonical input facts, profile/source hashes, claims, section content or CSS/calibration was changed. Coordinator must rebuild and regenerate new exact real artifacts before visual approval, preserving the earlier real run outputs.
