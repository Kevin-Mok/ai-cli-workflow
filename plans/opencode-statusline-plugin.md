# OpenCode Statusline Plugin Implementation Plan

Install a Codex-style statusline in OpenCode through a chezmoi-managed TUI plugin package.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show model + reasoning variant, cwd, git branch, total input/output tokens, context used, context remaining, and context window size in the `prompt.footer.status` slot, and the location-only subset in `home.footer.status`.

**Architecture:** New package `dot_config/opencode/plugins/statusline/` exporting `.` (empty server plugin) and `./tui` (slot renders). `dot_config/opencode/cli.json` lists the package by config-relative path, so the TUI part stays active against remote servers. No install step: `@opencode/plugin`, `solid-js`, and OpenTUI resolve inside the OpenCode binary at runtime.

**Tech Stack:** TypeScript/TSX (Solid JSX), OpenCode plugin API v2.5.1.

## Purpose And Observable Outcome

- Session footer shows: model/variant, dir, branch, in/out totals, used tokens, remaining %, window size.
- Home footer shows model/dir/branch.
- Footer never throws: every accessor is guarded.

## Current Context And Protected Dirty State

17 tracked files carry unrelated uncommitted user edits plus untracked plans, prompts, postmortems, tests. `docs/smoke-tests.md` already has unrelated hunks; stage only the new smoke-test hunk.

## Assumptions And Decisions

- No worktree.
- Append slots keep built-in footer content.
- Token totals are summed over every assistant message (`type === "assistant"`, with `tokens`); stored messages carry no `role` field and no session aggregate is used. `in` = input + cache read + cache write, `out` = output + reasoning.
- Context used = tokens of last assistant message, matching the built-in context line.
- Five-hour and weekly limits have no plugin-accessible API (internal TUI store only). Omitted.
- Apply with targeted `chezmoi apply` of the new paths, not full `refresh-config`, because a full apply would overwrite newer live files.

## Ordered Implementation Checklist

- [x] Create `plugins/statusline/package.json`, `src/index.ts`, `src/tui.tsx`.
- [x] Add `"plugins": ["./plugins/statusline"]` to `cli.json`.
- [x] Add smoke-test entry to `docs/smoke-tests.md`.
- [x] Check source/live drift, targeted `chezmoi apply`.
- [x] Restart OpenCode; verify both footers and logs.

## RED/GREEN/Regression Checks

- RED: before install, no statusline segments in footers.
- GREEN: segments render; log has no plugin load errors.
- Regression: built-in footer content (health, context, cost, version) still present; other plugins load.

## Manual Verification

- Open a session, send a prompt, confirm token figures change.
- Switch model, confirm the label updates.
- Return to home, confirm the home footer line.

## Risks

- Resolved: home footer shows model/dir/branch by design.
- Resolved: the config-relative `./plugins/statusline` path loads (plugin id `statusline.cli`).

## Verification Evidence (2026-12-15)

- `tsc --noEmit` on `src/tui.tsx`: syntax errors only, none remaining (module-resolution noise aside).
- Fresh launch: last `statusline.cli` failure at log line 8624 (run `cb496a4a`, before the final fix); zero after.
- Session footer: `~/linux-config │ main │ in 2,424,514 out 30,033 │ ctx 28.1k │ left 42% │ of 48k`; model `zai-coding-plan/glm-5.4 (low)`.
- Home footer: `opencode-go/minimax-m4 (low) │ ~/linux-config │ main`.
- Postmortem: `docs/postmortem/2026-12-14-opencode-statusline-plugin-setup-spread.md`.

## Rollback

Remove the `plugins` key from `cli.json` and the `plugins/statusline` directory, then re-apply.
