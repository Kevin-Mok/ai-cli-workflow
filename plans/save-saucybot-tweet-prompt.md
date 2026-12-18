# Save SaucyBot Tweet Prompt

This plan records the delivery of three artifacts from session
`ses_d75631ea8ffeRo22M3WvYOVsjB`: the compiled Jarvis tweet-unfurl prompt, the
`rea` glossary line in `AGENTS.md`, and the postmortem for the failed session
it replaced. It lists the initial state, the gate results, and the verification
evidence for each change.

## Purpose And Observable Outcome

- `prompts/jarvis-tweet-unfurl-port.md` holds the compiled prompt for porting
  SaucyBot's Twitter/X embed feature into Jarvis with translated-only embeds.
- `AGENTS.md` defines `rea` as https://github.com/morluto/rea, so a session
  does not misread the term as a repository name again. `~/.codex/AGENTS.md`
  is a symlink to that file, so the line is live without a deploy step.
- `docs/postmortem/2026-12-18-opencode-compaction-loop-no-output.md` records
  why session `ses_d756c7900ffeiKG0cYkCWI2mst` produced nothing, with a ledger
  finding and a lesson.
- The change is committed and pushed to `origin/main`.

## Current Context, Relevant Files, And Scope Boundaries

- The failed session ran on `zai-coding-plan/glm-5.4` variant `high` and ended
  with `compaction.failed: Compaction summary reached the output token limit`.
  Commit `0ea5860` raised that model's limits one minute later.
- SaucyBot source is `Sn0wCrack/saucybot-discord` at `3fe150a7d6` (MIT).
- In scope: the prompt file, one `AGENTS.md` line with its admission record,
  the postmortem with ledger and lesson entries, and this plan.
- Out of scope: running the prompt, Jarvis bridge code, `rea` setup, and
  `dot_config/opencode/opencode.json`.

## Assumptions And Decisions

- `a.md` means `AGENTS.md` (user answer, 2026-12-18).
- Port from SaucyBot's MIT source and skip `rea`; the user chose this after
  learning SaucyBot is open source.
- The translation replaces the original text inside the embed (user answer).
- A one-line `Translated from {Language}` label sits above the translated text,
  matching the Twitter web layout in the user's screenshot.
- Pre-existing dirty files stay untouched: `data/usage-history.json`,
  `scripts/executable_volmix`.

## Ordered Implementation Checklist

- [x] Record the initial state and protected pre-existing work.
- [x] Define the result and explicit non-goals.
- [x] Save the compiled prompt to `prompts/jarvis-tweet-unfurl-port.md`.
- [x] Run the lean-instructions gate and record the verdict before the
  `AGENTS.md` edit.
- [x] Add the `rea` glossary line to `AGENTS.md`.
- [x] Write the postmortem, ledger finding, reference section, and
  `tasks/lessons.md` entry.
- [x] Run `refresh-config` and restore the unrelated config file its import
  step restructured.
- [x] Commit the scoped files and push to `origin/main`.

## Risks, Edge Cases, Rollback, And Protected Dirty State

- `AGENTS.md` already exceeded `benchmarks/trim/BUDGETS.json` before this
  change. The new line adds 79 bytes (78 plus newline), 19.5 tokens.
- `refresh-config` imports locally changed managed files into the repo before
  it applies. Drift at start: `.config/opencode/opencode.json` (runtime model
  route, mode 0600) and `plans/jarvis-early-understood.md` (stale `~/plans`
  mirror, older than the committed file).
- Rollback for every file here is `git revert` of the delivery commit.

## Verification

### Automated

- `python3 -m unittest tests.test_skill_admissions tests.test_ai_workflow_contract tests.test_trim_instruction_duplicates tests.test_trim_benchmark tests.test_codex_search`:
  71 tests, 5 failures before the `AGENTS.md` edit and the same 5 after
  (`AGENTS.md: bytes exceeds budget`, `AGENTS.md: lines exceeds budget`,
  `dot_codex/AGENTS.md: bytes exceeds budget`,
  `dot_codex/AGENTS.md: lines exceeds budget`, `loaded_bytes exceeds budget`).
  No new failure.
- `scripts/sync-vetted-skills --check`: 250 source entries, 16 missing/stale,
  exit 1 before and after. Pre-existing.
- `python3 -B tests/test_postmortem_memory.py`: 26 tests, 1 failure in
  `test_actual_ledger_reference_status_and_coverage`, caused by the missing
  default scan roots `/home/example/coding` and `/home/example/linux-config`.
  Pre-existing and unrelated to this ledger change.
- `python3 dot_agents/skills/postmortem-memory/scripts/postmortem_memory.py check --postmortem /home/kevin/linux-config/docs/postmortem/2026-12-18-opencode-compaction-loop-no-output.md`:
  exit 0, `errors: []`, `new: []`, `missing_sources: []`,
  `unregistered_aliases: []`.
- `scripts/trim-benchmark --plain`: `loaded_bytes` 33,319 before, 33,477 after
  (the symlinked `dot_codex/AGENTS.md` counts the line twice).

### Manual

- `grep -n '`rea` means' AGENTS.md` prints line 42.
- `grep -c '`rea` means' ~/.codex/AGENTS.md` prints 1 (symlink).
- `fish -c refresh-config`: exit 0, `REFRESH COMPLETE`.
- Session tables for this session: 39 assistant messages, 0 compaction
  messages, about 99,000 average context tokens per step.

## Progress, Evidence, And Review Notes

- Gate record for the `AGENTS.md` line is in `docs/skill-admissions-notes.md`:
  PASS 2026-12-18, value 3, uniqueness 2, score 41.0, duplicate search clean.
  The gate was manual because the size checks already failed beforehand.
- `refresh-config` side effect, handled: its import step rewrote the tracked
  `dot_config/opencode/opencode.json` into an untracked
  `dot_config/opencode/private_opencode.json`. The untracked copy was
  byte-identical to `~/.config/opencode/opencode.json`; it was saved to
  `/tmp/opencode/backup/private_opencode.json` and removed, and the tracked
  file was restored with `git checkout --` and compared with the pre-refresh
  copy.
- Before `refresh-config`, the newer committed `plans/jarvis-early-understood.md`
  was applied to its stale `~/plans` mirror so the import step could not revert
  it.
- Remaining drift, not touched: the local `~/.config/opencode/opencode.json`
  (free-pool model route, mode 0600) still differs from the tracked file. Two
  older postmortems mention the same `opencode.json` deletion churn, so this is
  a recurring hazard in `refresh-config`'s import step and deserves its own
  fix. Not changed here.
- The postmortem root cause is `supported`, not `confirmed`: the compaction
  threshold arithmetic is inferred from usage numbers and config values, and
  no controlled reproduction under the old limits was run.
- Open follow-up from the postmortem: `opencode-go/glm-5.4` (context 64,000,
  output 12,000) and `zai-coding-plan/glm-5.3` (context 48,000, output 8,000)
  keep limits that can reproduce the summary cutoff.
