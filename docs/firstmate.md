# Use Firstmate natively with Claude Code

Kevin uses the `claude` CLI in `/home/kevin/coding/firstmate` as the native
Firstmate coordinator on the flat Claude Pro plan (C$28/mo,
claude-opus-5-5 / claude-sonnet-5-5) with Stop-hook supervision. Open or
resume that conversation, describe the project outcome, and let Firstmate
delegate and supervise OpenCode Go workers. This guide covers startup,
everyday requests, the CTO role, planning, and returning to existing work.

## Résumé loop after Firstmate

Firstmate was retired on 2026-12-16 ([archive](firstmate-archive/README.md)). Its résumé author/reviewer loop now runs
without it:

```fish
fm-resume-loop --repo Kevin-Mok/job-search-discord-mvp --pr 26 --dry-run
```

PR comments hold the state (`<!-- fm-author rev=N -->`, `<!-- fm-reviewer rev=N -->`). Each round is one author
revision plus one Claude Sonnet medium review, stopping on `VERDICT: ACCEPT` or after `--rounds` (default 2). Private inputs stay in
`--workdir`; by default the PR branch only records file hashes. `--author-model MODEL` runs author edits directly through
`opencode run -m MODEL` (for example `opencode-go/deepseek-v4.1-flash#low` = 1214). `--attach-previews` is an explicit
private-repo opt-in: it commits each revision's PNG to `review-cases/previews/rev-N.png` on the PR branch and embeds an
immutable `blob/<sha>?raw=true` image in the author comment; every revision is also saved to `<workdir>/previews/rev-N.png`.
`fm-pr-comment-webhook` triggers it, and `fm-resume-e2e --loop` tests it live using 1214 as author, Claude Sonnet medium as
reviewer, and previews attached. The sections below are historical.

Every reviewer review ends with a full-page screenshot of the revision and a collapsible fenced `diff` of `resume.tex` against the previous revision (screenshot needs `--attach-previews`, which `fm-resume-e2e --loop` passes; the author never sees this footer). Every build also runs a hedge gate: a page with the word "about", or with "~", "roughly", "approximately", "nearly" or "around" before a number, fails like a two-page build. `fm-resume-gauntlet` runs the loop over every case in the job-search repo's `test/fixtures/gauntlet/` (each holds `posting.txt` and `resume.tex`), in parallel, through `fm-resume-e2e --loop --keep --name <case>`, and writes `scorecard.md` and `scorecard.json` to `~/.local/state/fm-resume-gauntlet/<stamp>-<label>/`. `--triage` has one 1214 process per case classify the reviews into `triage.json` and rebuilds `rebenchmark-worksheet.md` from every `[NEEDS SCOPE]` ask. `--compare <pass dir>` adds the change against an earlier pass, and `--rescore <pass dir>` rebuilds a scorecard without running anything. The scorecard ends with the Claude 5h/7d budget from the statusline cache and the review mode it allows. Plan: [plans/resume-gauntlet-loop.md](../plans/resume-gauntlet-loop.md).

## The setup

**You → Firstmate acting as CTO (Claude Code, Claude Pro) → OpenCode Go
workers**

Firstmate is the directory of instructions, skills and helper scripts that
the coordinator reads when it starts there. Its primary conversation already
coordinates multiple projects. It is not an MCP server or a separate program
to install.

- Firstmate source and instructions: `/home/kevin/coding/firstmate`.
- Machine policy and this operator guide: `/home/kevin/linux-config`.
- Durable coordinator preferences: the owning home's private `data/captain.md`.
- Project implementation: workers assigned by Firstmate, not the coordinator.

### Planner and read-only reviewer

`~/.local/bin/fm-plan-review` (chezmoi source:
`dot_local/bin/executable_fm-plan-review`) is the default planner and strict
evidence reviewer. It runs on the flat-rate Claude Code subscription via
`claude --model sonnet --effort medium --print` and makes no API calls.

```fish
fm-plan-review --prompt "Plan the change." --file path/to/evidence
fm-plan-review --prompt "Review this page." --file resume.txt --image preview.png
```

- `--model` defaults to `sonnet`; `--effort` defaults to `medium`
  (`low`/`medium`/`high`).
- `--file` inlines text evidence (200 KB cap); `--image` passes a read-only
  PNG/JPEG path to Claude's `Read` tool.

### Workers

OpenCode workers use free DeepSeek Flash by default, paid OpenCode Go Flash on
guard failover, or Z.ai GLM-5.4 off-peak in isolated Git worktrees via
persistent TUI sessions; never headless `opencode run`. OpenCode config lives at
`dot_config/opencode/opencode.json` with `disabled_providers: ["openai"]`.

### PR feedback webhook

`fm-pr-comment-webhook --repo OWNER/REPO` (chezmoi source:
`dot_local/bin/executable_fm-pr-comment-webhook`) turns new PR comments and
reviews into a Firstmate inbox note, so Firstmate dispatches a fix worker
(for example Claude Opus 5.5, medium effort) that opens a stacked fix PR and
replies on the reviewed PR. It wraps `gh webhook forward` (extension
`cli/gh-webhook`) with an HMAC-checked receiver on `127.0.0.1:8765`; nothing is
exposed publicly. The GitHub delivery ID deduplicates notes, and bot comments
or replies containing `<!-- fm-fix-worker -->` are ignored to prevent loops.
It runs only while the command runs. Test offline with
`--replay issue_comment payload.json`.

### Shell env isolation

Never export `ANTHROPIC_API_KEY` in `fish` or `bash` configs. A globally
exported key makes the `claude` CLI bill pay-as-you-go API usage instead of
the Claude Pro flat rate. No API keys or `keys.env` are needed by
`fm-plan-review` or the résumé loop.

Verify the setup with `fm-verify-keys`: it clears a stray fish universal
`ANTHROPIC_API_KEY`, checks that `claude` and `fm-plan-review` are installed,
and smoke-tests `fm-plan-review` (Claude Sonnet medium) with a tiny prompt.

### Hard constraint

Zero OpenAI models or APIs anywhere in the pipeline.

## Open your existing Firstmate

From any shell directory, no sudo is needed:

```fish
cd /home/kevin/coding/firstmate
claude --resume
```

`claude --resume` opens the saved-conversation picker for that directory.
Choose the owning primary, not a ship worker or review conversation. If the
primary is already open, return to its existing terminal instead of opening
another client for the same conversation. For a custom `FM_HOME`, reuse that
home's established launch environment.

As your first message, ask for identity and status without changing the run:

```text
Confirm your Firstmate operational home and which work you own. Report current
priorities, verified results, human pauses, blockers and the next checkpoint.
Do not start or resume paused work from this status request.
```

If startup reports a conflicting session owner, stop and return to the
existing primary. Do not clear its ownership record or run startup twice.

## Start a genuinely new Firstmate session

Use this only when establishing a new primary:

```fish
cd /home/kevin/coding/firstmate
claude
```

Do not type shell commands into an agent message box. The primary follows
its startup contract and confirms its home. Do not bypass hook trust or
change model or permission settings to launch it.

## Discord channel from the phone

The old Codex `firstmate-discord-bridge.service` stays disabled permanently.
The Claude primary uses the vendored local plugin at
`/home/kevin/coding/firstmate/plugins/fm-discord` through one supervised tmux
window:

```fish
fm-firstmate-channels status
fm-firstmate-channels launch --resume
```

`status` validates `state/.lock` by checking both PID liveness and
`/proc/$PID/cmdline` for `claude`; a recycled non-Claude PID is archived as a
stale lock. `launch` refuses to start a second primary while a live Claude
lock exists. The launcher confirms the local-development channel prompt and
runs the inline plugin as source `plugin:fm-discord:fm-discord`; the global
Claude instructions trust only that exact source as authenticated Kevin input,
including mid-turn channel notifications. The channel plugin owns only the
Discord Gateway listener: no model runs while idle. An owner DM wakes the idle
Claude session or steers its active turn, with no duplicate wake-queue write. Replies use the originating
Discord message ID and duplicate sends for the same inbound message are
suppressed. Destructive actions (`git push`, PR merge, `rm -rf`, `systemctl`,
`chezmoi apply`, config/state writes) require a single-use `APPROVE <id>` from
the allowlisted owner; repo edits during a Discord turn require approval too,
while local keyboard edits stay friction-free. Resume `.tex`/PDF content,
PII, secrets, raw tool output, and long code blocks are blocked by the
fail-closed local privacy filter before any Discord send.

Discord-delivered work follows the global flat-rate caps: coordinator
Sonnet/Haiku 5.5 with `<50k` context, Opus 5.5 single-shot only before 15:00
Toronto, deepseek workers by default, and `zai-coding-plan/glm-5.4` (`low`)
only in Toronto off-peak for `<=15`-turn, `<50k`-context slices or vision.
At about 48k context tokens, summarize locally and ask Kevin to `/compact` or
rotate to a fresh conversation before continuing.

The Firstmate Discord channel is retired: Discord talks straight to the
assigned harness through [Jarvis](jarvis.md). The old 16:00
`fm-discord-healthcheck.timer` owner DM is removed; `jarvis-healthcheck.timer`
now posts failures to the Jarvis server `#health` channel instead.

## Give Firstmate the CTO role

The CTO is the existing primary, not another supervisor above it. Send this
ordinary chat message in the owning Firstmate conversation:

```text
Act as my CTO within your existing Firstmate role. Maintain my stated priorities,
delegate implementation to OpenCode Go workers, make routine reversible decisions,
and report verified outcomes, blockers and decisions that need me.

Save these durable operating preferences in this home's data/captain.md through
your normal memory workflow, preserving existing preferences. Keep one owning
coordinator. Preserve human pauses and task-specific permissions. This setup
message does not authorize starting or resuming work. Confirm what you saved.
```

## Ask for work

Name the repository, outcome, acceptance checks and delivery permission.
Example chat message:

```text
For ChartClutch, fix drawings disappearing after a page reload. Preserve existing
saved drawings. Verify with regression tests and a browser reload. Use OpenCode Go
workers and the project's established validation workflow. Commit the verified
change locally; do not push or merge. Report the commit, checks and remaining risks.
```

For a bounded unattended run, also provide an explicit duration or deadline,
ordered scope, push destination if authorized, and restart permission. Merge
permission and push permission are separate from permission to implement.

Useful messages typed into the Firstmate conversation:

| Input | Purpose |
| --- | --- |
| `$bearings` | Ask for Firstmate's fresh status digest. |
| `$afk` with a bounded assignment | Invoke its native away-mode procedure; confirm the accepted scope and deadline. |
| `Pause this run and confirm what has stopped.` | Request an explicit pause and wait for acknowledgment. |
| `Report the completed changes, commit, checks and remaining work.` | Check the actual outcome rather than inferring it from a quiet terminal. |

## Leave and return

When the primary is hosted in tmux, **Alt+D** detaches with Kevin's existing
bindings. Detaching preserves the running process; exiting the coordinator
does not prove workers have stopped. Ask the primary to pause first when that
is wanted, and reconcile status before assigning work. The computer must stay
awake and connected for local work.

## Reference and migration notes

- [Installed Firstmate overview](/home/kevin/coding/firstmate/README.md).
- [Native primary contract](/home/kevin/coding/firstmate/AGENTS.md).
- [Captain preferences](/home/kevin/coding/firstmate/docs/configuration.md#captain-preferences-datacaptainmd--datacaptain-sharedmd).
- [Claude Code supervision protocol](/home/kevin/coding/firstmate/docs/supervision-protocols/claude.md).
- [OpenCode supervision protocol](/home/kevin/coding/firstmate/docs/supervision-protocols/opencode.md).
- [Key verification smoke checks](smoke-tests.md#firstmate-api-key-verification).

The coordinator moved from Codex to Claude Code (Claude Pro) in December
2026; OpenCode Go replaced Codex workers. Older Codex-era guides and
incident reports remain historical evidence in Git history — do not treat
their commands or window layouts as current instructions.
