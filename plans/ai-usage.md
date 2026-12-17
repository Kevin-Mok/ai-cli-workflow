# AI usage CLI (`ai-usage`)

## Purpose and observable outcome

Give one read-only command that reports completed model/API running time and session counts per source for one local calendar day, like `codex-time` but for OpenCode (Go), Z.ai, OpenCode free and Claude Code. `dot_local/bin/executable_ai-usage` deploys through `refresh-config` to `~/.local/bin/ai-usage`. `ai-usage` prints an emoji-decorated four-row table; `--plain` or `CLI_PLAIN=1` prints ASCII; `--json` prints window, sources and diagnostics.

## Current context, relevant files, scope

- Built first as `codex-usage/scripts/agent_time.py`, then migrated here; that copy stays untouched.
- Files: `dot_local/bin/executable_ai-usage`, `tests/test_ai_usage.py`, `README.md` command row, `docs/smoke-tests.md`, `prompts/agent-running-time-cli.md`.
- Out of scope: Codex usage (`codex-time` covers it), cost or token totals, daemons, any write to source data.
- Protected dirty state: unrelated lc changes and a concurrent session's staged file are never staged by this work.

## Assumptions and settled decisions

- OpenCode `session_message.type = 'assistant'`; epoch ms; duration is `time.streamed - time.created` because `completed - created` includes tool time (all-time 86.5h vs 20.6h). Window by `time.created`. Incomplete or unstreamed turns are excluded with notes, never estimated.
- `opencode` provider is `OpenCode free` only for `-free` model ids; other providers show as `OpenCode (<provider>)`.
- Claude `totalAPIDuration` is ms (confirmed against `turn_duration` sums). The cost-state has no timestamp, so the transcript lands on the day of its latest `startTime`. Zero or missing totals are excluded with notes; `totalDuration` is never substituted. Subagent files have no cost-state today.
- Diagnostics are scoped to the selected day and hidden unless `--details`; JSON always carries them. The table is left-aligned by display width with a Total row.

## Checklist

- [x] Snapshot `git status --short`.
- [x] Port tests to `tests/test_ai_usage.py` plus house-style tests; observe RED.
- [x] Implement `executable_ai-usage`; GREEN (39 tests).
- [x] README row, smoke-test entry, retarget prompt.
- [x] Installed with `chezmoi -S "$PWD" apply ~/.local/bin/ai-usage` (full `refresh-config` skipped: it imports and applies the whole dirty tree while another session is active); live runs and cross-check.
- [x] Commit and push the owned paths.

## Risks, edge cases, rollback

- A Claude session spanning days is counted whole on one day.
- The OpenCode database runs in WAL mode; the read-only open needs the existing `-shm` file and writes nothing.
- Rollback: `git revert` the commit, delete `~/.local/bin/ai-usage`.
- `tests/test_cli_emoji_python.py::test_redshift_smoke_success_and_plain_escape` already failed before this change (i3 config vs `smoke_redshift_keys.py`); unrelated.

## Verification

- `python3 -m unittest tests.test_ai_usage -v`
- `ai-usage --date 2026-12-15 --json`
- `ai-usage --plain`, `CLI_PLAIN=1 ai-usage`, `ai-usage --opencode-db /nonexistent`
- Before and after sha256 of `opencode.db` and the transcript mtime list are identical.

## Progress and evidence

- 39 tests in `tests.test_ai_usage` pass; `tests.test_zai_quota` passes.
- 2026-12-15 America/Toronto cross-check (separate SQL and JSONL read): OpenCode 13 / 8124.195s, Z.ai 5 / 2407.456s, OpenCode free 23 / 2337.081s, Claude Code 27 / 2569.82s. Identical to `ai-usage --json`.
- sha256 of `opencode.db` and the transcript mtime list are identical before and after the runs; two runs give identical output.
- Missing database: `error:` on stderr, exit 2.
