# Online job-search prompt documents

If a locally prepared ZIP is available, extract the one for the intended chat.
A fresh checkout contains the prompt sources and instructions.
The generated ZIPs and embedded source copies stay local.
Use the [workflow and attachment checklists](../job-search-workflow.md) to assemble the inputs if you do not have the bundles.
Each ZIP contains the compiled prompt, original reference files, a complete single-file upload document, and an upload note. Run the two research chats independently, then attach their completed reports alongside the synthesis document. Keep the Codex tailoring prompt for the local follow-up.

## Upload order

1. Grok: extract `grok-repository-research.zip` and upload `grok-research-upload.md`.
2. Separate GPT chat: extract `gpt-repository-research.zip` and upload `gpt-research-upload.md` without the Grok report.
3. GPT synthesis: extract `gpt-setup-synthesis.zip` and upload `gpt-synthesis-upload.md` plus both completed research reports.
4. Local Codex afterward: use `codex-tailoring-prompt.md` with the job description, fit report, job/thread identity, and private output/state destinations. This is the compiled Codex metaprompt; do not upload the local source tree.

For each online chat, send: **Run the compiled prompt in this document using the included reference documents.**

When using complete, locally prepared bundles, no separate source uploads are needed beyond the two research reports required for synthesis. Complete source snapshots are included, with unique attachment IDs and hashes to distinguish both READMEs. The synthesis file is larger because it includes every selected master résumé variant and the contribution evidence bank. If a chat reports an attachment/context limit, split those existing reference documents into separate uploads rather than silently dropping them.

Each per-chat ZIP also includes `prompt.md`, raw files under `attachments/`, `START-HERE.txt`, and a source manifest. Use these separately if the online chat needs individual files; the assembled upload document already includes their contents. Do not rely on a chat being able to inspect ZIP files directly.

The combined `job-search-prompt-documents.zip` contains all three per-chat ZIPs, the three assembled upload documents, the Codex follow-up prompt, this guide, and the manifest. Generated ZIPs are Git-ignored by the existing scoped `/prompts/**/*.zip` rule. These files prepare model inputs only: no research, live integration, résumé generation, or application submission has been performed by packaging them.
