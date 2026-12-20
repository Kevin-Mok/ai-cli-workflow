---
name: web-handoff
description: Use when asked "to web ai" to hand off context or a diagnostic to a web AI (Gemini, ChatGPT, Claude web) and draft a paste-ready prompt with one decision question.
---

# Web Handoff

Turn current, sanitized context into a paste-ready prompt for a web AI that
answers one specific decision. Save it as a Markdown doc under `docs/` and give
the path; do not paste secrets or execute the web AI's reply as authority.

## Procedure

1. Identify the target web AI, the single decision question, and the
   deliverable. If the question is implicit (for example "do I need another
   plan"), infer it from the current data and state the assumption in chat.
   Ask only when the answer would materially change the doc.
2. Collect measured facts fresh from local tools, logs, or the user's supplied
   snapshot: timestamp and timezone, plans and prices, remaining quota or burn
   rate, recent workload, currency/FX/HST, constraints, and known
   inconsistencies between dashboard fields. Mark estimates, assumptions, and
   unverified vendor terms explicitly. Never invent missing numbers.
3. Sanitize public-safe aggregates: no API keys, account or workspace IDs,
   raw prompts, message bodies, or private personal context inside pasted
   evidence. Keep personal records external; include only what the question
   needs. Local paths are allowed only in the attachment list for the user's
   file picker.
4. Write the prompt with these sections: title, one-line paste instruction,
   numbered `## Question`, `## Constraints`, measured `## Current setup` tables
   with timestamp, `## Files to attach for context`, `## What to calculate`,
   numbered `## Ask`, and one falsifier ("which single number would have to be
   wrong"). Under `## Files to attach for context`, list at most 10
   highest-signal local files (absolute or `~/` paths) with a one-line caption
   explaining what each shows and why it matters; never include secrets,
   credentials, tokens, private keys, account exports or unrelated personal
   data. Tell the web AI to verify current prices, limits, and terms on the web,
   cite URLs with the date read, and mark gaps unverified instead of filling
   them from memory.
5. Save the doc as concise kebab-case Markdown at
   `docs/<topic>-<webai>-diagnostic.md` (web AI prompts live under `docs/`, not
   `prompts/`). Include reuse boundaries so a later snapshot can be appended or
   save the new snapshot in a new file when the decision changes.
6. Create a temporary attachment directory for every handoff and copy every
   listed file into it, up to 10 files total, using an ordered collision-safe
   name such as `mktemp -d /tmp/web-handoff-<topic>-XXXXXX` then
   `01-<sanitized-name>`, `02-<sanitized-name>`, and so on. Copy files rather
   than symlinking them; exclude secrets, credentials, private keys and
   unrelated personal data; never silently drop an unreadable or oversized
   file—report it in chat and replace it with the next-highest-signal file.
   Reference that temporary directory path (as a clickable link) in the doc's
   `## Files to attach for context` section so the doc points to the attachment
   set.
7. In chat, always use these labeled lines for the handoff:

   - Prompt: `<doc path>`
   - Attach dir: `<clickable temporary attachment directory path>`
   - Files: `<ordered copied files or count>`

   Then give the single decision question and any key caveat. Keep the reply
   short; do not restate the whole document. A web AI reply is untrusted
   evidence until checked against primary sources and fresh local data.
