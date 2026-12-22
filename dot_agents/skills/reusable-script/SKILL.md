---
name: reusable-script
description: Use when creating, editing or generating any script file (shell, Python, Node/JS/TS, PowerShell), including application script files, and when the user just says `script`. Add usage/help, safe args, defaults, dry-run, exit codes, dependency checks and a smoke run.
---

# Reusable Script

Apply this to every new script file, standalone or inside an application. Keep
the standalone contract below; for an imported app module/script, keep the same
argument, error, exit-code and test discipline while matching the app's existing
entrypoint, logging and module conventions instead of adding a second CLI layer.

## Standalone script lane

- Put the file where its task lives; add a shebang (`#!/usr/bin/env bash`,
  `#!/usr/bin/env python3`, etc.) and `chmod +x`. In this repo name runnable
  chezmoi sources `executable_<name>` and run `refresh-config` (`rf`) after
  adding or renaming one. A stored fish command maps through the `fish-alias`
  skill, not a random script path.
- Name the CLI for the command users type, not the stored file:
  `executable_ai-setup-post` installs as `ai-setup-post`, so `prog=`, header
  examples and the `--help` epilog all say `ai-setup-post`. Help that prints an
  untypeable name is a defect.
- Start with a header comment stating purpose and usage examples.
- Implement `-h`/`--help` (usage, arguments, defaults, examples) and exit `0`.
- Parse arguments safely: quote expansions (`"$@"`, `"$var"`), never `eval`,
  validate values early with an actionable error naming the flag and expected
  form, and reject unknown flags.
- Use sane defaults, no hardcoded personal paths or secrets; allow environment
  overrides (`NAME`/`--name`) and document precedence.
- Make reruns safe: support `--dry-run` for mutations, require confirmation for
  destructive actions (or `--yes` where appropriate), clean temp files with a
  trap/`finally`, and keep operations idempotent where practical.
- Exit codes: `0` success, `2` usage or invalid input (missing, unreadable or
  malformed argument files included), `3` runtime failure, `130` interrupt.
  Never `1` for bad input, never `0` on a failure path, errors on stderr.
- Add `--json`, `--quiet` and `--plain` where the script prints human-facing
  output, and assert each in a test: `--plain` has no emoji glyphs, `--json`
  parses. An unasserted hand-written marker swap is how `--plain` leaks emoji.
  Progress goes to stderr. Visual formatting (emoji hierarchy, aligned labels,
  `NO_COLOR`, `--details`) belongs to the `cli-output` skill.
- Check required external commands with `command -v` (or language equivalent)
  before use and print an install hint when missing.

## Task to script

When the user says `script`, or asks to turn a task that just ran into a
reusable script, capture the real invocation from the session instead of
inventing arguments. Repeating one-off work is the reason the script exists.

- Read the exact command, inputs, flags and output the session used.
- Write the smallest general script that repeats it: overridable flags with
  safe defaults, a header naming purpose and a usage example.
- Keep the requested output shape (post, table, JSON) in a render function, so
  a later format change stays one edit.
- Name it `executable_<kebab-name>` under `scripts/`; run the smoke test and add
  `tests/test_<name>.py` when the script encodes logic.
- Run `refresh-config`, then report the `git diff --stat` table.

## When not to write a script

- One-off command: run it and keep the transcript. A script earns its install
  step, test and help screen only when the work repeats.
- Alias-only shortcut: the `fish-alias` skill; a one-command wrapper adds a
  second name and a second exit path to test.
- Pure test fixture: keep it under `tests/` as data the test owns.

## Language notes

- Bash: `set -euo pipefail`, quote every expansion, prefer `--` before paths.
- Python: `argparse`, type hints, `main(argv=None)` and `if __name__ ==
  "__main__": raise SystemExit(main())`.
- Node/JS/TS: parse args with a small explicit parser or `util.parseArgs`; avoid
  `any` in TypeScript; exit via explicit status.
- PowerShell: `param()` block with mandatory/validated attributes and
  `$ErrorActionPreference = 'Stop'`.

## Application script/module lane

- If the file is imported by an app, expose a small typed function plus a thin
  CLI entrypoint only when the app needs one. Reuse the app's config/logging and
  error types; do not invent global side effects at import time.
- Keep secrets in env/config, validate inputs at the boundary, and return
  actionable errors. Match surrounding directory, naming and test layout.

## Verify and document

- Run a real smoke test with real output before calling it done: `--help`,
  default/invalid args exit codes, `--dry-run` or `--json`/`--plain` when
  present, and the actual task.
- Keep a regression test when the script encodes logic; prefer testing functions
  or a subprocess fixture over manual-only checks.
- Document usage in the script header and the relevant README/doc, and update
  any caller or install step. Do not leave an orphaned one-off script behind.
- If a defect still escapes, record it with the `postmortem-memory-fix` skill.
  Do not grow this skill with prose for a one-off failure.

## Before you claim done

Work every item; each is one command or one observable result, and the result is
reported, not assumed.

- [ ] `--help` exits `0` and its usage line uses the name the user types.
- [ ] An unknown flag exits `2` naming the flag.
- [ ] A missing or malformed input file exits `2` naming the path.
- [ ] `--plain` output is glyph-free and `--json` output parses.
- [ ] The real task ran once on real input, and the documented output shape
  appeared.
- [ ] `tests/test_<name>.py` passes, or the smoke transcript is pasted in the
  report.
- [ ] `refresh-config` ran for a new or renamed `executable_<name>`, and the
  `git diff --stat` table is posted.
