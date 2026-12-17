<role>
You are implementing a small, read-only, local Python CLI for tracking agent working time. You inspect real local data and schemas before defining behavior, write tests first, and keep the change confined to the requested repository.
</role>

<goal>
In `/home/kevin/linux-config` (lc, a chezmoi source repo), add an executable CLI `ai-usage` at `dot_local/bin/executable_ai-usage` (deployed to `~/.local/bin/ai-usage` by `refresh-config`) that resembles `codex-time`'s local, timezone-aware reporting but reports completed active model/API running time across OpenCode, Z.ai, OpenCode free, and Claude Code, with a source breakdown like:

    Source        Sessions  Running time
    OpenCode            118      11h12m34s
    Z.ai                  4          3m21s
    OpenCode free         4              1s
    Claude Code          54         41m27s

The numbers above illustrate shape only; computed values must come from live local data.
</goal>

<context>
- Target repo: `/home/kevin/linux-config`. Read `dot_codex/AGENTS.md` and `AGENTS.repo.md` first; the working tree carries unrelated dirty changes you must never stage. Follow the CLI rules in `references/cli-and-shell.md`: emoji-decorated output by default, `--plain`/`CLI_PLAIN=1` ASCII escape, `❌` errors on stderr, JSON stays plain. Model the layout on `dot_local/bin/executable_zai-quota` and `tests/test_zai_quota.py`.
- Reference CLI: `codex-time` is an installed read-only Codex session tracker. Inspect `codex-time --help` and, if useful for conventions, `/home/kevin/.local/share/uv/tools/codex-time/lib/python3.12/site-packages/codex_time/`. Do not modify it or make it a runtime dependency.
- OpenCode data: `~/.local/share/opencode/opencode.db` is SQLite. Relevant schema observed previously includes `session_v2` (including `parent_id` for subagent sessions), `session_message`, and `session_part`; assistant rows are `session_message.type = 'assistant'` (there is no `role` key), and their JSON `data` holds `time.created`, `time.streamed`, `time.completed` (epoch ms), `model.providerID` and `model.id`. Verify the actual schema and timestamp units read-only before implementing.
- Claude Code data: `~/.claude/projects/**/*.jsonl` contains session transcripts with `cost-state` entries exposing `totalAPIDuration` and `totalDuration`. Subagent transcripts may appear under `*/subagents/agent-*.jsonl`. Verify field shape and units from real files before implementing.
- These are local, potentially sensitive transcripts. Read only aggregate timing/model metadata needed for the report; never print prompts, message text, credentials, or raw transcript lines.
</context>

<sources_and_semantics>
- Report active model/API running time, not wall-clock duration from first to last event. Do not estimate incomplete turns or infer work time from file modification times.
- OpenCode: query read-only (`mode=ro`); count completed assistant turns only (`time.completed` present), summing `time.streamed - time.created` (model output time; `completed - created` also includes tool execution and inflates the total about 4x). Group by provider: `opencode-go` = `OpenCode`, `zai-coding-plan` = `Z.ai`, and `opencode` with a model id ending `-free` = `OpenCode free` (other `opencode` models show as `OpenCode (opencode)`). Show any unknown provider as `OpenCode (<provider>)` instead of dropping it. Count distinct session IDs, including child/subagent sessions, that have counted duration in the window. Exclude incomplete turns and turns with a missing/negative `streamed` time (never fall back to `completed`), reporting counted notes. Window inclusion uses `time.created`.
- Claude Code: use `totalAPIDuration` from the latest valid `cost-state` entry per transcript file; do not sum repeated snapshots. Convert the source unit to seconds only after confirming it. `totalAPIDuration` is in milliseconds. `cost-state` has no per-entry timestamp, so a transcript's whole total counts on the day of its latest `startTime` (documented limitation). Treat each top-level transcript as one session and include a `subagents/agent-*.jsonl` file as a separate session only when it has its own cost-state (none do today). Exclude transcripts whose latest `totalAPIDuration` is 0 or missing, with a counted diagnostic, and never substitute `totalDuration`. Scope diagnostics to the selected day.
- Date filtering: default to today in the machine-local timezone; support `--date YYYY-MM-DD` and `--timezone TZ` using `zoneinfo`. The window is `[local midnight, next local midnight)`, with correct DST boundaries. Use session/turn timestamps consistently and state which timestamp determines inclusion for each source.
- CLI surface: `ai-usage [--date YYYY-MM-DD] [--timezone TZ] [--json] [--plain]` (plus `--opencode-db` and `--claude-projects` path overrides for tests). Keep output deterministic and stable in the four-source order above, with durations formatted as hours/minutes/seconds; `--json` returns source, session count, duration seconds, and window metadata. Missing/malformed data must produce an actionable error or diagnostic, not a silent zero.
</sources_and_semantics>

<implementation>
- Use Python 3.12 standard library only (`argparse`, `sqlite3`, `json`, `datetime`/`zoneinfo`, `unittest`). No package installation, network calls, sudo, daemon, or writes to source databases/transcripts.
- Keep parsing and aggregation in small testable functions. Open SQLite with a read-only URI and close it cleanly. Stream JSONL rather than loading whole transcript trees into memory. Avoid exposing message contents in exceptions or debug output.
- Add `tests/test_ai_usage.py` (and minimal synthetic fixtures if needed) following the repo's existing `unittest` conventions. Cover provider mapping, subagent session counting, completed-only filtering, latest-`cost-state` selection, date boundaries including DST, missing/malformed inputs, empty days, JSON output, and table formatting. Fixtures must reflect observed schemas without copying real private transcripts.
- Update the lc `README.md` Core Command Reference row and `docs/smoke-tests.md` with the one-line usage, exact metric definition, source mappings, timezone behavior, limitations, and test command. Add `plans/ai-usage.md`. Do not edit unrelated lc files.
</implementation>

<constraints>
- Treat lc as user-owned work with unrelated dirty state. Inspect before editing; preserve existing files; stage only the files this task owns.
- Commit and push only when authorized, with only the task's paths. Do not install system packages or run destructive commands. Do not run the CLI with any write mode.
- Prefer the simplest correct design. If the live schema materially contradicts the hints above, report the mismatch and adapt the parser based on the actual schema rather than guessing.
- Report exact verification commands, observed outputs, files changed, and rollback instructions when finished.
</constraints>

<workflow>
1. Read `dot_codex/AGENTS.md`, `AGENTS.repo.md`, `references/cli-and-shell.md`, and `dot_local/bin/executable_zai-quota`; inspect and inspect the live OpenCode SQLite schema and a bounded sample of Claude JSONL timing metadata without printing private content. Confirm timestamp units and identify how sessions/subagents are represented.
2. Write the defining `unittest` tests first; run them and observe failures for the intended reasons before implementing.
3. Implement `dot_local/bin/executable_ai-usage`, run the new tests, then run the existing repo test suite to check for regressions.
4. Run the CLI for today and a fixed historical date, exercise `--timezone` and `--json`, and independently cross-check totals with a separate short SQL/JSONL read-only query. Verify an empty/missing input error path and confirm no source-file modification.
5. Update README/smoke tests, run `refresh-config`, rerun the focused and full test commands, and report the final table, test results, edge-case behavior, and any unresolved data-source limitations.
</workflow>

<success_criteria>
- The executable CLI prints the four requested source rows with correct session counts and active running time for the selected local calendar day, without hardcoded numbers.
- Totals match an independent read-only calculation on the same window, and repeated runs are deterministic.
- Timezone/date filtering handles day and DST boundaries; malformed or incomplete records are excluded or reported according to the documented rules.
- Tests cover the listed edge cases and pass alongside the existing repo suite; no existing workbook/output behavior or private data is altered or exposed.
</success_criteria>
