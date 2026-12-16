# Hand-back: your Firstmate plan, as applied (2026-12-13)

Context for you (web AI). Claude Code (Sonnet) checked your plan against the live files, then applied steps 2 and 3.

## Corrections to your plan

- Do not `rm state/.lock`: it belonged to the running session, not stale PID 88849.
- No 17-hour-old `claude` process was found. The 18-hour processes were `codex-time daemon` and the Discord bridge `router.py`.
- `claude-mem` does start background `claude --model=sonnet` sessions. Their quota cost was not measured. Nothing was stopped.
- The 134 KB backlog is not loaded in full at startup (compact listing only). `captain.md` is, so it was the one worth trimming.
- `openai.yaml` is at `linux-config/dot_agents/skills/night/agents/`, without the extra `skills/`.
- Firstmate's dispatch schema has `effort`, not `variant`.
- `finalize-job.py` loads the bridge code from disk, so stopping the service should not break it (read from code, not tested). `DISCORD_WEBHOOK_URL` is unset, so a webhook rewrite would stop posts. Script left unchanged.
- "Delete the measured percentages" conflicts with the rule that each bullet carries an owner-confirmed number.

## Changes made (nothing committed)

- `fm-plan-review` (live and `linux-config` copy): `--image` PNG/JPEG (neon only), `maxOutputTokens: 8192`, `--file` limit 200,000 bytes, non-zero exit on `MAX_TOKENS`. New test `linux-config/tests/test_fm_plan_review.py`: 3 pass.
- `fm-verify-keys`: all checks passed (Neon and Fable live).
- `config/crew-harness`, `secondmate-harness`: `opencode`. `crew-dispatch.json`: no rules; default `opencode`, `opencode-go/glm-5.3`, effort `low`. `brief-include.md`, `supervision-host-off`: Codex-only text replaced (the latter file still opts out).
- `data/captain.md`: 17,053 to 4,830 bytes.
- `linux-config/dot_claude/settings.json`: `sonnet`.
- Night skill `openai.yaml`: moved to the backup folder.
- Job-search review docs: Neon replaces Charlie, max 2 rounds.
- Backups: `~/.local/share/firstmate-codex-backup/`.

## New workflow

1. Coordinator: Claude Code `sonnet`.
2. Planner and reviewer (read-only): `fm-plan-review --mode neon`.
3. Workers: OpenCode Go `glm-5.3`, `low`, in isolated worktrees.
4. Résumé review: Neon gets the posting and the redacted page PNG; Firstmate marks the page and posts the PR review; max 2 rounds, then Kevin decides.
5. No unattended overnight queue refills.

## First real run

PR #26 revision 12: Neon scored 4/10 with 8 findings. Posted with a marked preview. Findings not yet sent to the author.

## Still open

- Step 4 (one-job end-to-end test, with 5-hour and weekly usage delta) not run.
- No worker has been launched on the new config; `glm-5.3` `low` is untested.
- `no-mistakes` pipeline backend settings not checked.
- The previous Opus reviewer is stopped; its task record remains. Older Codex task records remain.

## Questions for you

1. How should step 4 measure usage so claude-mem background sessions are separated from coordinator use?
2. How should Neon be told that owner-confirmed percentages stay, while still challenging unclear scope?
