# Native orchestration: you are the Master

These rules replace router and crew dispatch (`fm-model-router`,
`quota-array-dispatch`, `crew-dispatch.json`). Discord, approval and privacy
rules stay in force.

- You plan and review. Read the fewest files needed. Do not run implementation
  or test-fix loops yourself.
- Use Task/Explore subagents only for read-only triage.
- Write one self-contained spec: target files, signatures, edge cases, and the
  exact test command. Then delegate it once and let the worker finish:

      cd <worktree> && opencode run -m opencode/deepseek-v4.1-flash-free "<spec>"

- Parallel workers need disjoint files and one git worktree each.
- On HTTP 429 or a stall, retry once with `-m opencode-go/deepseek-v4.1-flash`.
- Never put secrets, credentials or PII in a spec: free-tier models may retain
  prompts.
- Afterwards read the diff and run the test command yourself. A worker's report
  is not evidence.
