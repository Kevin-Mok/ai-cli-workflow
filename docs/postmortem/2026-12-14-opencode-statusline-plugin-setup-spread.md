# OpenCode statusline plugin failed at setup and read

- Date: 2026-12-14
- Status: verified_fix (2026-12-15)
- Root-cause confidence: confirmed
- Component: `dot_config/opencode/plugins/statusline/src/tui.tsx`
- Scope: OpenCode 2.5.1 TUI plugin (`role=cli`), all OpenCode sessions on this machine

## Symptom

Every OpenCode launch showed `Plugin failed: ./plugins/statusline` with
`Run /plugins to view details.` The statusline segments never rendered, and
the built-in footer stayed intact. `~/.local/share/opencode/log/opencode.log`
recorded 20 `plugin operation failed` warnings, all `plugin=statusline.cli`:

| Error | Stage | Count | Window (UTC) |
| --- | --- | --- | --- |
| `Spread syntax requires ...iterable[Symbol.iterator] to be a function` | setup | 15 | 02:17:04 – 02:24:26 |
| `src/tui.tsx: Unexpected token (79:43)` | read | 5 | 02:25:58 – 02:26:18 |

First failure: run `7ab603b3`, `2026-12-15T02:17:04.977Z`. Last failure: run
`cb496a4a`, `2026-12-15T02:26:18.967Z`. Per-run counts: `7ab603b3` 8,
`0ab49cee` 7, `cb496a4a` 3, `8c1518cc` 2.

## Impact

The new Codex-style statusline was absent for the nine minutes of testing
(2026-12-14 local). No data loss, no effect on other plugins or sessions.

## Cause

Five defects in the first `tui.tsx` draft, each surfacing only after the
previous one was fixed:

1. `sync()` from `context.ui.navigation` returns a Promise; `{ ...sync() }`
   spread it and threw at setup.
2. `createMemo<Seg[]>(() => {` in a `.tsx` file parses as JSX; the single
   generic needs a second argument (`createMemo<Seg[], Seg[]>`).
3. A stray trailing comma in the `model.find` predicate (`(m) => m.id === id,)`).
4. The variant was read from `variant.list()`, whose result shape differs;
   the variant lives at `context.ui.model.current()?.variant`.
5. Assistant messages were selected by `m.role === "assistant"`, but the
   stored message has `type === "assistant"` and no `role`, so every token
   segment vanished.

## Remedy

Fixed all five in `tui.tsx`: `context.data.session.message.list(sessionID)`
replaces the spread, `createMemo<Seg[], Seg[]>`, predicate comma removed,
variant from `context.ui.model.current()`, and `type === "assistant"` with a
`tokens` guard. Installed from the chezmoi source with a targeted
`chezmoi apply` of the OpenCode paths. Live and repo copies match
(`diff -rq` clean).

## Verification

- `tsc --noEmit` on `tui.tsx` reports only module-resolution noise (unresolved
  `@opencode/*`, `@opentui/*`, `solid-js`), no syntax errors.
- Fresh launch after the final fix: log grew to 8998 lines, the last
  `statusline.cli` failure is at line 8624 (`cb496a4a`, before the fix was
  applied); zero failures after.
- Session footer row 48: `~/linux-config │ main │ in 2,424,514 out 30,033 │ ctx
  28.1k │ left 42% │ of 48k` beside the built-in `ctrl+p commands` and
  `~/linux-config:main`; model segment `zai-coding-plan/glm-5.4 (low)`.
- Home footer: `opencode-go/minimax-m4 (low) │ ~/linux-config │ main` beside
  version `2.5.1`.

## Limitations

- Five-hour and weekly usage limits have no plugin-accessible API (internal
  TUI store only) and are omitted.
- `tsc` cannot resolve the packages that ship inside the OpenCode binary, so
  the type check is a syntax check only.
- Each defect was masked by the one before it, so a clean log requires a
  fresh launch per fix rather than a single end-to-end run.
