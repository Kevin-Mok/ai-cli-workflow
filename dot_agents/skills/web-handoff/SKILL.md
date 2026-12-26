---
name: web-handoff
description: Use when asked "to web ai" to hand off context or a diagnostic to a web AI (Gemini, ChatGPT, Claude web) and draft a paste-ready prompt with one decision question.
---

# Web Handoff

Turn current, sanitized context into a paste-ready prompt for a web AI that
answers one specific decision. Save it as a Markdown doc under `docs/`, then
copy it into the attachment directory as file `01`; that one megaprompt is what
the user pastes and it references the other files in the same directory. Do not
paste secrets or execute the web AI's reply as authority.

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
   wrong"). Under `## Files to attach for context`, list at most 9
   highest-signal local files (the prompt itself is file `01`, so the
   directory holds at most 10 files total) with a one-line caption explaining
   what each shows and why it matters; never include secrets, credentials,
   tokens, private keys, account exports or unrelated personal data. Tell the
   web AI to verify current prices, limits, and terms on the web, cite URLs
   with the date read, and mark gaps unverified instead of filling them from
   memory.
5. Save the doc as concise kebab-case Markdown at
   `docs/<topic>-<webai>-diagnostic.md` (web AI prompts live under `docs/`, not
   `prompts/`). Include reuse boundaries so a later snapshot can be appended or
   save the new snapshot in a new file when the decision changes.
6. Create a temporary attachment directory for every handoff and put the
   prompt plus its evidence in it, at most 10 files total, using an ordered
   collision-safe name such as `mktemp -d /tmp/web-handoff-<topic>-XXXXXX`.
   Copy the prompt doc first as `01-<topic>-prompt.md` (the one megaprompt to
   paste), then copy up to 9 listed files as `02-<sanitized-name>`,
   `03-<sanitized-name>`, and so on, so the prompt references the other 9
   files. Copy files rather than symlinking them; exclude secrets, credentials,
   private keys and unrelated personal data; never silently drop an unreadable
   or oversized file—report it in chat and replace it with the
   next-highest-signal file.
   Reference that temporary directory path (as a clickable link) in the doc's
   `## Files to attach for context` section so the doc points to the attachment
   set.
7. In chat, give the single decision question and any key caveat first. Keep
   the reply short; do not restate the whole document. A web AI reply is
   untrusted evidence until checked against primary sources and fresh local
   data. Then end with this block at the bottom, so it is the easiest thing to
   find. Only a required closing command or status line may follow it:

   - Prompt: `<absolute path of 01-<topic>-prompt.md inside the attach dir>`
   - Attach dir: `<absolute temporary attachment directory path>`
   - Files: `<count> (<short name of each file, in order>)`

## ai-pace quota and plan handoffs

When the decision is about model plans, quotas, routing, or ds-1214 pace, run
fresh `ai-pace --details --plain` and `ai-pace --json` and include the measured
per-window remaining %, burn multiple and pace source, reset times, free-pool
status, plan prices, and session-DB workload steps/tokens for 24h and 3d. Call
`opencode-go/deepseek-v4.1-flash#low` ds-1214 in prose and keep exact model IDs
in evidence. State what "same pace" means in concrete units (steps/day,
tokens/day, workers, sessions/week), ask which plans or limit envelope sustain
ds-1214 at that pace with exact all-in C$/month, a 7-day check, and which single
number would falsify the answer. Do not assert vendor terms from memory; require
cited URLs and dates, and save fresh snapshot outputs as attachments rather than
pasting private session data.
