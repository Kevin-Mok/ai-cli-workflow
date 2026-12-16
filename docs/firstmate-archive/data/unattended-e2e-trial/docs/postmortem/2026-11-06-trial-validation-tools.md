# Trial validation tooling

The required lint check could not start because ShellCheck is absent from PATH.
Implementation regressions were green before this tool check; no runtime behavior failure is claimed.

- Symptom: `bash bin/fm-lint.sh` exits 1 naming missing ShellCheck 0.11.0.
- Impact: lint verification remains incomplete until the repository-pinned tool is available.
- Evidence: ../../lint-first.log.
- Current status: inspecting the repository installer and using a task-private tool destination, without changing global configuration or adding runtime dependencies.
- Next steps: install the existing required lint tooling privately, run lint, record its result.
- Memory ownership: this worker is authorized to write only its isolated worktree and named task material; tracked `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` updates are outside that scope, and installed memory must stay read-only.

## Resolution

The repository-pinned installers succeeded into `/home/kevin/coding/firstmate/data/unattended-e2e-trial/tools` only.
ShellCheck 0.11.0 and actionlint 1.7.12 are available through a command-local PATH; no global install, runtime dependency, or user configuration change was made.
The required lint check passed; evidence: ../../final-lint.log.
The postmortem lookup returned no directly applicable missing-ShellCheck finding; the repository installer's explicit missing-tool diagnostic was authoritative.
No new engineering learning is needed beyond the already-documented pinned installer.
The outstanding canonical ledger review/hash entry is `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/` because this worker's write scope excludes it; installed memory remained read-only.

## Learning closure

The supervising Firstmate completed the canonical source registration and targeted validation during the same task.
The final task-private `postmortem-learning-check.json` retains current reviewed-hash and check evidence.
There is no outstanding installed-memory or global-tool installation action.
