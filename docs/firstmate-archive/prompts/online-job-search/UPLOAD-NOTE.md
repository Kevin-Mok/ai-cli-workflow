# Job-search research upload note

Use the locally prepared ZIPs to carry the prompts and their reference documents to separate online chats.
If a bundle is unavailable, assemble its inputs from the [workflow and attachment checklists](../job-search-workflow.md). Extract each ZIP, upload its Markdown document, and send the instruction below. Static attachments are already embedded in each document.

## Upload order

1. Grok: extract `grok-repository-research.zip` and upload `grok-research-upload.md`.
2. A separate GPT chat: extract `gpt-repository-research.zip` and upload `gpt-research-upload.md`. Keep this research independent; do not supply Grok's report yet.
3. GPT synthesis, after both reports are complete: extract `gpt-setup-synthesis.zip` and upload `gpt-synthesis-upload.md` together with the completed Grok and GPT research reports.

For each chat, send:

> Run the compiled prompt in this document using the included reference documents.

The ZIPs include a START-HERE note and a scoped source manifest. Upload the Markdown document after extraction rather than depending on the chat to unpack a ZIP. No separate README, architecture, browser-source, or resume-evidence uploads are needed; those static references are embedded where required.

The synthesis package includes personal resume and contribution evidence. Keep it private. The two completed research reports must be supplied later; they are not included in these packages. Sources are dated snapshots, so the executing model must re-check changing repository and service claims.

Packaging does not run the research, connect integrations, generate resumes, or submit applications. Applications remain manually submitted. The existing local Codex follow-up is `codex-tailoring-prompt.md`; it is not needed for either initial research chat.
