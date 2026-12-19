---
name: cli-output
description: Use when asked to build, create, change or review any script, CLI or TUI that prints human-facing output, to apply emoji hierarchy, aligned labels and actionable errors; prefer OpenTUI for TUIs.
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
- Make the default human view self-contained and good UX with emojis where
  helpful: fold context facts, limits, pace, and track status into the primary
  table or section. Do not add a redundant second `Context`/`Item | Value`
  table, notices block, or duplicate summary when the same facts can live in
  the main table.
- Left-align column headers and cells (numbers too, unless a column is truly
  numeric and alignment aids scanning). Wrap or split long headers and cells
  onto multiple lines instead of widening past the terminal; keep every default
  output line within 120 display columns (ideally <=116) and test with wide
  emoji counted by display width.
- Add `--plain` (ASCII, no color, no emoji). Respect `NO_COLOR` for ANSI color
  while keeping emojis. Only colorize when stdout is a terminal.
- Keep machine output (`--json`, CSV, paths, status tokens) untouched and silent
  under `--quiet`; never put progress on stdout when stdout is machine-readable.
- Put raw diagnostics behind `--details`; keep default output short with
  actionable warnings, one line each.
- Long-running or blocking phases show ongoing progress (activity, elapsed time,
  or reliable percentage) on stderr.
- Test `--help`, default, `--plain`, piped stdout and `--json` before claiming done.

## Interactive TUIs

- New full-screen or interactive terminal UI: use OpenTUI
  (`@opentui/core` + `@opentui/react`, Bun; https://github.com/anomalyco/opentui,
  docs https://opentui.com/docs). Keep another toolkit only when the project
  already uses one or its language rules OpenTUI out.
- Keep a non-interactive path: the same data through subcommands with
  `--json`/`--plain`; open the TUI only when stdout is a TTY.
- Verify headless: `tmux new -d -s t -x 120 -y 40 '<cmd>'`, `tmux send-keys`,
  `tmux capture-pane -pt t`, assert the expected text; drive it from a fake
  data source, not live services.

## Example: `ai-pace` before and after

Before: bare table with `%%/day`, `THROTTLE` repeated, no glyphs, no color,
no `--plain`, path printed raw.

After:

```
🧭 ai-pace  Mon 2026-12-14 12:36 EST  🌙  Z.ai off-peak (0.5x, 2x allowance)

ℹ️ QUOTA LANES
  LANE            WINDOW  LEFT    RESETS IN  SUSTAINABLE               STATUS
  Claude Pro      5h      100%    4h23m      545.7%/day                🟩 ON PACE
  Codex Free      720h    80%     27d21h     5.0%/day                  🟩 ON PACE

💰 WHAT TO USE NOW
  🟢 Editor / quick coding      OpenCode Go (ds-1214, 80% left)
  🧩 Feature slice (<15t/<50k)  zai-coding-plan/glm-5.4
```

## Anti-patterns

- A redundant second `Context`/`Item | Value` table or headerless duplicate
  info block repeating the primary table.
- Long single-line tables that overflow 120 columns instead of wrapping cells.
- Right-aligned column headers or emoji counted as one display column.
- Emoji on machine output or inside JSON keys.
- Misaligned columns from counting emoji as one character.
- Warnings that name a lane without the action to take.
- Hiding all detail behind flags, or dumping raw errors by default.
