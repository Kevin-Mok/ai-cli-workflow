# Non-OpenAI Firstmate Workflow

Prepare a local Gemini research packet for evaluating a non-OpenAI Firstmate setup. The packet separates current Firstmate capability from historical preferences and run-specific settings, then asks Gemini to compare current official provider sources and propose a bounded pilot.

## Purpose and observable outcome

Produce a reviewable research packet consisting of this living plan, a concise context dossier, a prompt-only Markdown file, and an upload note, with the individual upload files in an ignored temporary directory. Include the three supplied Dot transcripts as separate files so they can be selected individually in web upload forms.

This task prepares research material only. It does not upload the packet, change Firstmate or account settings, request a login, buy a subscription, authorize an overnight run, or decide to switch providers.

## Current context and scope

- The approved brief is `/home/kevin/.codex/attachments/10754275-46d3-4568-a7b4-c653e54a7f92/approved-plan.md`.
- The active checkout contains extensive unrelated modified and untracked work. Initial `git status --short` was captured before any repository modification. Preserve every pre-existing path; edit only this plan, the new dossier and prompt, and the ignored packet.
- The three supplied transcripts are already untracked at `docs/dot-transcripts/transcript.md`, `transcript-2.md`, and `t-3.md`. Read them as private historical source material; do not edit, stage, or repeat unrelated personal/job-search content in the dossier or prompt.
- Upload copies live in ignored `prompts/upload-temp/non-openai-firstmate-workflow/`; originals remain at their supplied paths.
- The Firstmate checkout was inspected read-only at `5a879390f0c9cc01caf354d15781e995ff206722`. Its selected README, supervision, and runtime-backend sources were clean; its working tree has unrelated dirty paths. Do not modify that checkout.
- `dot_agents/skills/feedback-memory/feedback.log` records an older Codex-only/no-Claude preference. This task reopens it for evaluation only; it does not authorize authentication or a live switch.
- The local personal-context helper refused retrieval because `/home/kevin` is a Git ancestor. This is the same known boundary recorded in the approved brief; use only the approved brief, supplied transcripts, and inspected Firstmate sources.

## Decisions and boundaries

- Firstmate remains the intended local coordinator. Evaluate a separate high-reasoning reviewer that can inspect evidence and send bounded direction to Firstmate, alongside lower-cost worker options.
- The target workflow must not use OpenAI models or APIs. OpenAI may appear only as a value comparison and must not be recommended as a target component.
- Current Firstmate source lists several supported primary harnesses. Gemini and Antigravity (`agy`) are documented/code-supported as crew or scout adapters, with important primary/secondmate limits. Do not describe a worker adapter as a supported primary.
- Treat “T3” and “Fable” as unresolved names until a current source identifies the exact product/model. A local Fable model label is not enough to resolve the intended meaning.
- Treat the OpenCode/DeepSeek credit claim as unverified. Do not count promotional or inferred credits in the baseline budget.
- Budget is all-in per month in CAD: $100 target, $150 acceptable, $200 stretch ceiling. Separate subscriptions from API usage and disclose FX, tax, quota, and credit assumptions.
- Use transcripts only to distinguish durable workflow signals from run-specific settings and unproven results. Historical times, quota percentages, project/job details, or runtime claims are not standing policy.
- Do not make a product recommendation based on stale prices, untested compatibility, or a model's promise to keep working. Require dated official citations and host-enforced budget/deadline controls.

## Ordered implementation checklist

- [x] Capture initial repository status and identify protected dirty work.
- [x] Read the approved plan, active repository instructions, relevant Firstmate docs/source, feedback, and lessons.
- [x] Verify source claims and classify transcript context without changing either checkout.
- [x] Write this living plan, the context dossier, and the external-research prompt.
- [x] Copy the prompt, dossier, upload note, and three transcripts as individual files into the ignored upload directory.
- [x] Confirm file membership, run the targeted credential scan, and verify Git ignores the directory.
- [x] Review the final diff and record exact verification results, limits, and handoff details here.

## Risks and rollback

- The upload folder contains copies of complete private Dot transcripts, including unrelated job-search material. It is ignored locally and has not been uploaded. The upload note and prompt tell Gemini to use only relevant workflow evidence and never reproduce unrelated details.
- Firstmate docs include version-scoped observations. Gemini must refresh current vendor and host behavior from official sources; no research result is asserted by this packet.
- `README.md` and many unrelated files are already dirty. Do not rewrite or stage them. The ignored folder rule `/prompts/upload-temp/` covers only temporary upload material.
- Rollback is limited to removing the new plan, dossier, prompt, and ignored upload folder, without touching transcript sources or pre-existing changes.

## Verification plan

1. Inspect the three Markdown deliverables for scope, source attribution, current-versus-historical distinctions, official-source requirements, and authority boundaries.
2. Run a targeted credential-pattern scan over the upload files; inspect every hit before classifying it.
3. Confirm the folder contains the prompt, dossier, upload note, and all three transcript files.
4. Run `git check-ignore -v prompts/upload-temp/non-openai-firstmate-workflow/` and record the matching rule.
6. Do not claim that Gemini researched vendors or that any proposed pilot, login, subscription, account change, or provider switch was performed.

## Progress and evidence

Initial `git status --short` was captured before edits. The approved plan, canonical instructions, ExecPlan contract, relevant feedback/lessons, transcript excerpts, current Firstmate docs/source, and the `personal-context` skill were reviewed. The personal-context helper refusal is expected from the approved brief's known ancestor-Git guard; no retry was made.

Firstmate source review at `5a879390f0c9cc01caf354d15781e995ff206722` confirmed multiple primary harnesses, a persistent-TUI OpenCode protocol, a Claude Stop-hook protocol, and crew/scout-only limits for Gemini and Antigravity. A binary-inclusive source search matched random bytes in `assets/banner.png`; rerunning with Git's binary exclusion produced no tracked text-source match for DeepSeek or T3.

The initial ZIP was removed. The folder check passed with exactly seven expected files; SHA-256 comparisons passed for all six copied source files. The targeted private-key, token, credential-assignment, and email scan found no matches. `git check-ignore -v prompts/upload-temp/non-openai-firstmate-workflow` matched `.gitignore:42:/prompts/upload-temp/`, and `test ! -e prompts/non-openai-firstmate-workflow.zip` confirmed the archive is absent. No transcript originals were removed.

The targeted Firstmate text-source search found no DeepSeek or T3 matches after excluding binary assets. Gemini research, upload, logins, purchases, runtime tests, and provider changes have not occurred. No commit or push was requested or made.

## Review notes

The dossier corrects the approved brief's shorthand: Firstmate's README lists more primary harnesses than OpenCode and Claude Code. The packet records the local source snapshot and asks Gemini to check current official provider terms, prices, limits, privacy, and compatibility. No active preference change has been made. The three raw transcripts remain separate files only because the approved plan explicitly required all three; the upload note tells Gemini to ignore unrelated content and identifies their sensitive nature.
