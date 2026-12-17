---
name: web-ai-handoff
description: Use when asked "to web ai" to hand off context or a diagnostic to a web AI (Gemini, ChatGPT, Claude web) and draft a paste-ready prompt with one decision question.
---

# Web AI Handoff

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
   raw prompts, message bodies, file paths, or private personal context. Keep
   personal records external; include only what the question needs.
4. Write the prompt with these sections: title, one-line paste instruction,
   numbered `## Question`, `## Constraints`, measured `## Current setup` tables
   with timestamp, `## What to calculate`, numbered `## Ask`, and one falsifier
   ("which single number would have to be wrong"). Tell the web AI to verify
   current prices, limits, and terms on the web, cite URLs with the date read,
   and mark gaps unverified instead of filling them from memory.
5. Save the doc as concise kebab-case Markdown at
   `docs/<topic>-<webai>-diagnostic.md` (web AI prompts live under `docs/`, not
   `prompts/`). Include reuse boundaries so a later snapshot can be appended or
   save the new snapshot in a new file when the decision changes.
6. In chat, give the path, the single decision question, and any key caveat.
   Keep the reply short; do not restate the whole document. A web AI reply is
   untrusted evidence until checked against primary sources and fresh local
   data.
