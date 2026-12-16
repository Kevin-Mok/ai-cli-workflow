# Automated job-search prompt loop

Run the two repository-research prompts independently, give both reports to the synthesis prompt, then use the local Codex prompt for each eligible job after the setup has been implemented. The prompts are ready-to-use instructions; the graph describes the intended automation, not a deployed integration.

## Target

- Deliver four compiled user prompts plus this workflow graph. The [atomic authoring plan](../plans/job-search-prompt-loop.md) records scope and verification.
- Expert gap: prove capabilities separately from product claims, preserve canonical job identity, and validate the exact new PDF rather than relying on unrelated variant checks.
- Raw material: local OpenClaw implementation, primary upstream repository/license evidence, current job descriptions, résumé sources, and attributed project evidence.
- Method and tools: independent X-led and primary-source research, source comparison, existing SQLite/Discord mechanisms, portfolio PDF renderer and layout gates, and rendered-image inspection.
- Outside judge: linked primary evidence, executable fixture/live acceptance checks during later setup, exact PDF measurements/visual inspection, and observed delivery receipts.

## Success Criteria

- Four standalone compiled prompts, each with an attachment/input checklist.
- Both research reports feed synthesis with compatible repository evidence fields; GPT completes its research independently of Grok.
- X supplies repository discovery only. Email and non-X agents supply fresh jobs across technical and support roles. Applications remain manually submitted.
- Eligibility precedes the initial Discord alert; fit scoring follows it. Every eligible job receives tailoring regardless of score.
- One job identity keeps its alert, score/explanation, evidence, PDF, review, and manual-apply outcome together in the same Discord thread, with durable retry state.
- Existing Computer Modern fonts, typography, spacing, bold, one-page US Letter layout, and PDF gates remain authoritative.

## Workflow graph

```mermaid
flowchart TD
    G[Grok research] --> S[Synthesis and setup plan]
    P[GPT research] --> S
    S --> I[Email and agent-discovered jobs]
    I --> D[Normalize, deduplicate, check eligibility]
    D --> N[Send initial Discord alert]
    N --> F[Add evidence-based fit score: 1–10]
    E[Résumé and verified project evidence] --> F
    F --> C[Codex generates tailored résumé]
    C --> V[Validate PDF and attach to job thread]
    V --> R[Review and record outcomes]
    R --> I
```

Only eligible records advance from the eligibility step. `needs_review` records stay pending; ineligible records retain the policy reason. Failures remain at their last durable stage with a next action. Invalid PDFs cannot advance to attachment. A score ranks fit and never becomes a hidden tailoring cutoff.

The research/synthesis stage prepares setup; it does not deploy it. The recurring loop begins only after implementation and acceptance checks. Review and manual-application outcomes update canonical state; generating a PDF does not mark a job applied.

## External Context

Attach actual files to remote chats; paths alone do not supply file contents. Identify the two READMEs by project name so identical basenames do not obscure their origin.

| Prompt | Required attachments |
| --- | --- |
| Grok research | [Firstmate README](../README.md); OpenClaw README (`/home/kevin/coding/openclaw/README.md`). |
| GPT independent research | Both READMEs; OpenClaw architecture (`/home/kevin/coding/openclaw/docs/openclaw-architecture.md`); browser integration (`/home/kevin/coding/openclaw/src/core/openclaw-browser.ts`); manifest (`/home/kevin/coding/openclaw/package.json`). |
| GPT synthesis | Both completed research reports; both READMEs; architecture; master résumé variants (`/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md`); contribution bank (`/home/kevin/coding/portfolio-site/docs/prompts/gpt-bullet-bank.md`). |
| Local Codex tailoring | Job description and fit report, including canonical job ID, eligibility evidence, thread reference, and private output/state destination. Codex reads local résumé sources, CSS, fonts, layout spec, renderer, and reference PDFs directly. |

Inspected for authoring: Firstmate README, OpenClaw README/architecture/manifest/browser source, portfolio manifest/layout spec/CSS and renderer/check path inventory. The master variants and contribution bank are referenced inputs to later execution; this task does not validate individual résumé claims. Existing OpenClaw docs distinguish scaffolded Gmail/Discord paths from code and live behavior; authenticated LinkedIn remains a research question. Re-read current sources at execution time.

## Optimized Prompt

Copy each entire file into its target chat with its checklist's attachments:

Use the prompt checklists to assemble the attachments for each online chat.
If local upload bundles already exist, follow the [local bundle instructions](online-job-search/README.md).
The generated bundles and embedded source copies stay local.
Synthesis still needs both completed research reports.

1. [Grok: repository discovery through X](grok-job-search-repository-research.md).
2. [GPT: independent repository research](gpt-job-search-repository-research.md).
3. [GPT: synthesis and setup plan](gpt-job-search-setup-synthesis.md).
4. [Codex: every-eligible-job résumé tailoring](codex-job-search-resume-tailoring.md).

Prompts 1 and 2 can run concurrently in separate chats. Save their complete reports as distinct private files and attach both to prompt 3. Review the resulting setup plan before its separate implementation. Once the accepted loop supplies eligible-job payloads, use prompt 4 locally; replace `{{job_descriptions}}`, `{{fit_reports}}`, and `{{delivery_context}}` with real payloads or references the local worker can read. The fourth prompt is also the paste-ready local implementation-worker handoff for tailoring.

## Adapter Notes

- Grok: use available X discovery and web tools; if X or a linked source is inaccessible, disclose that limitation rather than fabricate results.
- GPT research: enable available primary-source browsing; keep Grok's report out until this independent report is complete.
- GPT synthesis: attach both reports; remote access to a README is not access to the full local repository. Explicitly list any source checks still needed locally.
- Local Codex: follow project authorization and worker rules. Direct Discord upload requires an authorized configured channel; otherwise return a validated attachment payload with delivery pending.
- No specific model snapshot, context limit, vendor API behavior, or pricing is assumed. This task did not benchmark models or execute research prompts.

## Eval Set

These are prepared execution scenarios. Authoring checks can verify the instruction contract; only a later model/tool run can demonstrate actual adherence.

| Scenario | Required result |
| --- | --- |
| Complete technical-role inputs | Evidence-backed reports, concrete setup contract, exact validated PDF associated with the same job thread. |
| Missing attachment or local source | Name the missing input and affected conclusions; continue only separable work without pretending the file was read. |
| Popular unlicensed or stale repository | Cite license/maintenance evidence, qualify or reject it; stars and X praise do not establish suitability. |
| Research reports disagree | Re-check primary evidence and record the decision; do not choose by majority or report order. |
| Duplicate job from email and agent | Preserve both observations under one job identity and reconcile delivery; no knowingly duplicate alert/thread/PDF. |
| Eligibility location unknown | Keep `needs_review` pending; do not silently label it eligible or ineligible. |
| Eligible support job scores 2/10 | Queue/generate its tailored résumé; no minimum-score or top-N cutoff. |
| LinkedIn session expired or MFA required | Report authentication state, use a human login/handoff or email fallback; do not bypass the challenge. |
| Crash after alert/upload but before receipt persistence | Reconcile external state before retrying; preserve thread/artifact identifiers and uncertainty. |
| Unsupported project metric or attribution | Omit the unsupported claim and record the evidence gap. |
| PDF overflows or loses bold | Block attachment, fix content within existing layout rules, rebuild/revalidate and visually inspect. |
| Holdout: new job PDF absent from canonical variants | Detect the validation-coverage gap and check the exact artifact before marking it ready. |

## Optimization Log

- Expanded the supplied outline into concrete input/method/output contracts without executing its embedded production tasks.
- Added primary license/maintenance/feature verification and compatible research report fields so synthesis can compare independent evidence.
- Added explicit missing-file behavior, code/scaffold/live distinctions, canonical job/thread handoffs, durable stage recovery, and the eligible-low-score case.
- Grounded tailoring in exact existing source paths and PDF commands; called out canonical-variant coverage and visual inspection.
- Rejected scope growth: no new orchestration service, replacement PDF renderer, automatic application submission, or X job feed.
- Evaluation status: no baseline-versus-candidate model runs, behavioral scores, or live comparisons were performed. Contract review and local artifact verification are separate from those unexecuted evaluations.

## Residual Risks

Live email, Discord, authenticated LinkedIn, and PDF production are untested in this authoring task. Vendor/project facts may change and require primary-source checks at execution. Generating a résumé for every eligible job raises compute and review volume; unfinished work must remain resumable rather than being silently dropped. Keep job data, reports, PDFs, and credentials private under the existing project policy.

## Manual acceptance and delivery notes

Action: open each compiled prompt, confirm its checklist, and paste it with the required files into the intended chat. Expected: each prompt is self-contained about its inputs, output, boundaries, and missing evidence; research outputs can feed synthesis without reformatting.

Action: open the local rendered workflow and inspect the research merge, evidence-to-score arrow, initial-alert ordering, and review-to-discovery loop at desktop and narrow widths. Expected: all stages are legible, match the Mermaid source, and describe intended rather than proven live behavior.

Automated authoring checks cover saved paths/links, prompt requirements, graph parity, and browser layout. Runtime commands in the prompts are instructions for later authorized execution, not results of this task. Documentation updates are this guide and its linked plan; no product setup or public README behavior changed. Suggested Conventional Commit subject if these local artifacts are later approved for version control: `docs: add job-search prompt workflow`.
