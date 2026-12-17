---
name: discord-output
description: Use when writing, changing or reviewing Discord messages, bot replies, webhooks, embeds or alerts to apply emoji hierarchy, concise scannable structure and safe mentions.
---

# Discord Output

Discord is chat, not a terminal. Shape human-facing bot replies, webhooks,
embeds and alerts for quick scanning on desktop and narrow mobile screens. Use
`cli-output` for terminal or script text instead.

## Checklist

- Open with one **bold** title line: a context or status emoji, the topic, and a
  short status when it adds meaning. Keep the default message self-contained.
- Add emoji hierarchy on the title, row labels or badges, warnings and errors.
  Use one leading emoji per line. Keep text readable when glyphs are stripped,
  and never put emoji inside code blocks, commands, paths or JSON.
- Use Discord markdown: `**bold**`, `` `inline code` ``, `-` bullets and `>`
  quotes. Discord does not render `#` headings or Markdown tables; never send
  ANSI/color escapes or raw HTML. Use a fenced code block only for multi-line
  aligned data or commands, and keep it about 60 display columns or narrower.
- Fold context, limits, pace and status into the primary lines or bullets. Do
  not repeat them in a second summary or context block. Prefer one short bullet
  per item over wide ASCII tables that wrap badly on mobile.
- Use readable durations (`4h 20m`, `2d 03h`) and plain-language status words.
  For bot or webhook timestamps, Discord `<t:unix:R>` markup is good UX; keep a
  plain time and timezone when the text may be copied or privacy-filtered.
- Keep warnings and errors actionable: what happened plus the next action, one
  short line each. Put raw logs, JSON and full diagnostics behind a follow-up
  message, thread, attachment or explicit request.
- Respect Discord limits: 2000 characters per message and about 4096 for an
  embed description. Split long output on line boundaries, never inside a code
  block without closing and reopening the fence.
- Never emit `@everyone` or `@here`. Suppress mention parsing on bot and webhook
  posts (`allowed_mentions: {"parse": []}`) unless the user explicitly needs a
  ping, and mention people only when needed.
- Keep machine output (JSON, status tokens, commands, paths) exact and
  undecorated. Run outbound text through the privacy filter before posting.
- Check the rendered dry run before claiming done: emoji-stripped readability,
  mobile line width, intact fenced blocks, mention safety and message length.

## Example: Claude usage alert

Before: flat dump with internal labels.

```
Claude usage update: session initial, week initial
session 57% used (resets Dec 17 16:20 EST) · week 47% used (resets Dec 17 18:00 EST)
```

After:

```
📊 **Claude usage** · baseline
🟨 **Session** · 57% used · resets Dec 17 16:20 EST
🟩 **Week** · 47% used · resets Dec 17 18:00 EST
```

## Anti-patterns

- Flat plain-text dumps, `key=value` walls, ANSI color, terminal tables, `#`
  headings or Markdown tables.
- Duplicate summary, context or footer blocks repeating the main lines.
- Emoji on every word, or inside JSON, commands and code blocks.
- Long single lines that wrap unpredictably on mobile.
- Truncating a message or splitting mid-code-fence at the 2000-character limit.
- Unsuppressed `@everyone`/`@here`, or mentions that are not needed.
- Vague warnings without a concrete next action.
