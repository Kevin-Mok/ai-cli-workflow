---
name: user-doc
description: Use when asked to write a simple feature-specific testing doc: usage close to current flow, smoke check, expected output and Markdown viewer steps.
---

# User Doc

Write one short testing doc for a named feature. Base it on the repo's real
workflow, not a generic tutorial.

## Scope

Use for a user-requested feature testing or usage doc that should be opened in
a Markdown viewer. Do not replace the shared checklist in
`docs/smoke-tests.md`; use `smoke-test-capture` for shared manual checks.

Default path: `docs/<feature>-testing.md`, or the user's path.

## Find The Current Workflow

Read the feature's entry point, existing docs, and tests. Identify the command
or action a user already runs and the nearest smoke check.

Keep usage close to that flow: same command names, flags, paths, and order.
Avoid setup or unrelated alternatives unless needed for the smoke test.

For `agy`, start from `agy-runner` and `docs/agy-runner.md`; use its existing
`agy-runner --smoke --plain` check instead of inventing a new flow.

For `opendesign`, start from `scripts/setup-opendesign.sh` and
`docs/opendesign-testing.md`; use the plain `opencode run -m
opendesign/deepseek-v4.1-flash-eco ...` check after `opencode service restart`,
keep `--standalone` as fallback, and use the existing `ai-pace --details` lane
check as the smoke test.

## Write The Doc

Use this structure and keep it short:

```markdown
# <Feature> Testing

## Workflow Usage
<Shortest real usage path next to the current workflow, with copyable commands.>

## Smoke Test
<One copyable command or action.>

## Expected Output
<Exact observable output and exit status.>

## Open In Viewer
In Neovim: `nvim <path>`, then press `<F8>` to toggle the `github-preview.nvim`
Chrome preview window. Press `<F9>` to stop and restart the preview if needed.
```

Include prerequisites only when the smoke test fails without them. Prefer one
command and one expected result over a list of options.

## Verify And Open

- Check every command, path, and expected result against the repo. Run the
  smoke test when it is safe and non-mutating; otherwise say what was verified
  and do not invent live output.
- Open the finished doc in the Markdown viewer: `nvim <path>`, then press `<F8>`
  to toggle `github-preview.nvim`. If Neovim or the browser is unavailable,
  report the exact failed step.
- Reply with the doc path, smoke command, expected result, and viewer step.
