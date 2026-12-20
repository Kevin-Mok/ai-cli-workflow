# Personal Context Version Control

## Purpose And Outcome

Keep the private personal-context store versioned in its existing private Git
repository and backed up to its private Gitea remote on a schedule. The storage
helper must keep working inside the repository root, and runtime lock/cache
files must stay out of history.

## Current Context And Scope

- Private store: `/home/kevin/coding/personal-context` (Git repository with
  private `origin` on the Gitea host).
- Storage helper rejects any `.git` marker in an ancestor directory. A stray
  empty `/home/kevin/.git` directory blocked updates even though the designated
  private root is allowed to own its own `.git`.
- The private repository already tracks `ai-context/context.json` and
  `ai-context/project-knowledge.json`; `.context.lock`, `ai-context/cache/`, and
  untracked incident notes needed an explicit policy.
- In scope: a reusable sync command, a user systemd timer, private repository
  ignore rules, documentation, and pushing the pending private changes.
- Out of scope: publishing content to a public remote, changing the helper's
  storage contract, or touching unrelated dirty linux-config work.

## Assumptions And Decisions

- The existing Gitea repository is the intended private backup target.
- Sync commits all eligible private-store changes but excludes runtime lock/cache
  paths; it rebases onto upstream before pushing and never force-pushes.
- A failed sync leaves local commits intact and reports the error; the timer
  retries next hour.

## Implementation Checklist

- [x] Record initial state and protected dirty work.
- [x] Remove stray empty home `.git` directory and confirm helper validation.
- [x] Add private repo ignore rules and commit pending private context changes.
- [x] Add `personal-context-sync` script with safe flags and exclusions.
- [x] Add hourly user systemd timer and install units.
- [x] Add regression test, README note, and smoke-test entry.
- [x] Run tests, refresh config live, sync/push private repo, push linux-config.

## Risks And Rollback

- Unrelated linux-config edits (`dot_config/opencode/opencode.json`, untracked
  helper output `os`, `subprocess`, `sys`) remain untouched. `refresh-config`
  imported the local opencode edit as a renamed source; it was restored to the
  pre-existing modified `opencode.json` state after applying units.
- Pending private changes are committed before pushing; if push fails, local
  history still holds them.
- Rollback: remove the script/timer files and disable the timer; disable the
  private repository `.gitignore` only if runtime-file tracking is desired.

## Verification

- `python3 ~/.agents/skills/personal-context/scripts/context_store.py validate`
- `python3 -B -m unittest tests/test_personal_context_sync.py -v`
- `personal-context-sync --dry-run --json`
- `git -C /home/kevin/coding/personal-context status -sb`
- `git -C /home/kevin/coding/personal-context ls-remote origin main`
- `systemctl --user list-timers personal-context-sync.timer`
- `systemctl --user start personal-context-sync.service`

## Progress

- Removed empty `/home/kevin/.git`; helper validation returned `ok: true` with
  99 entries, 3 questions, 97 projects, 6 findings.
- Confirmed Gitea remote `gpt-personal-context` reports `private: true`.
- Private repo: added `.gitignore`, committed runtime ignore and pending
  context/postmortem updates (`96489af`, `1878473`), pushed `main` to private
  `origin`; local and remote `main` both resolved to `1878473`.
- Added sync script, hourly timer/service, regression tests, README note, and
  smoke-test entries; applied script and units live; timer is active.
- `test_personal_context_sync.py` (3 tests) and
  `test_personal_context_store.py` (19 tests) passed.
- `personal-context-sync --dry-run --json` reports clean, ahead 0.
- Ran `personal-context-sync.service` manually: `Result=success`,
  `ExecMainStatus=0`.
