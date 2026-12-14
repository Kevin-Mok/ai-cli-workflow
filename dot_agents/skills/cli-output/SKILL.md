---
name: cli-output
description: Use when creating, changing or reviewing any script or CLI that prints human-facing output, to apply emoji hierarchy, aligned labels and actionable errors.
---

# CLI Output

Human-facing script and CLI output follows `references/cli-and-shell.md`.
Apply it by default; do not ship flat plain-text dumps from a new tool.

## Checklist

- Add decorative emojis to the title, section headings, row labels or badges,
  warnings and errors. Keep the text readable when glyphs are stripped.
- Give structure: a timestamp/context header, grouped sections, aligned label and
  value columns, readable durations (`4h 27m`, `3d 05h`) and plain-language
  status words. Align by display width so wide emojis do not break columns.
- Add `--plain` (ASCII, no color, no emoji). Respect `NO_COLOR` for ANSI color
  while keeping emojis. Only colorize when stdout is a terminal.
- Keep machine output (`--json`, CSV, paths, status tokens) untouched and silent
  under `--quiet`; never put progress on stdout when stdout is machine-readable.
- Put raw diagnostics behind `--details`; keep default output short with
  actionable warnings, one line each.
- Long-running or blocking phases show ongoing progress (activity, elapsed time,
  or reliable percentage) on stderr.
- Test `--help`, default, `--plain`, piped stdout and `--json` before claiming done.

## Example: `ai-pace` before and after

Before: bare table with `%%/day`, `THROTTLE` repeated, no glyphs, no color,
no `--plain`, path printed raw.

After:

```
🧭 ai-pace  Mon 2026-12-14 12:36 EST  🌙  Z.ai off-peak (0.5x, 2x allowance)

ℹ️ QUOTA LANES
  LANE            WINDOW  LEFT    RESETS IN  SUSTAINABLE               STATUS
  Claude Pro      5h      100%    4h23m      545.7%/day                🟩 ON PACE
  Cursor Free     month   100%    2d03h      47.0%/day                 🟢 USE NOW (EXPIRING)

💰 WHAT TO USE NOW
  🟢 Editor / quick coding      Cursor Free (use now: 100% left, resets in 2d03h)
  🧩 Feature slice (<15t/<50k)  zai-coding-plan/glm-5.4
```

## Anti-patterns

- Emoji on machine output or inside JSON keys.
- Misaligned columns from counting emoji as one character.
- Warnings that name a lane without the action to take.
- Hiding all detail behind flags, or dumping raw errors by default.
