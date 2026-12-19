---
name: discord-msg
description: Use when the user wants a short casual Discord message for friends summarizing anything ("discord-msg", "tldr for the group chat", "make it a Discord msg"); not bot alerts or webhooks.
---

# Discord Msg

Turn any input into one short Discord message a friend will actually read. Chat
voice, not a report or a terminal dump. Use `discord-output` for bot replies,
webhooks and alerts instead.

## Rules

- Default to 1-4 short lines, under about 400 characters. Cut anything a friend
  would scroll past.
- Lead with the point or funny bit. One idea per line.
- Keep names, numbers, links, dates and results exact. Compress everything else.
- Match the user's tone. Do not invent hype, reactions or facts not in input.
- Plain Discord markdown only: `**bold**`, `` `code` ``, `> ` quote. No headings,
  tables, ANSI, HTML or heavy emoji.
- Never `@everyone` or `@here`; do not ping people unless asked.
- Keep under Discord's 2000-character limit. Split only when the content truly
  needs multiple messages.
- Output only the copy-paste message unless the user asks for variants or notes.

## Examples

Input: long changelog for Jarvis Discord bridge (mentions, chat window,
reminders, privacy filter, tweet unfurl).

Output:

> **Jarvis updates**
> - Replies to pings and stays chatty for 5 min
> - `/remind` reminders, optional ping
> - Private info filtered before the model sees it
> - X links unfurl with translation
