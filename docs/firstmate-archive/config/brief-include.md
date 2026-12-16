# Standing agent stack

Claude Code (`sonnet`) coordinates. `fm-plan-review --mode neon` is the read-only planner and reviewer. Workers are OpenCode Go (`opencode-go/deepseek-v4.1-flash`, `low` effort) in isolated worktrees. Do not use OpenAI models or APIs. If a required tool cannot run, report the blocker. Preserve the selected delivery path and all required validation gates.
