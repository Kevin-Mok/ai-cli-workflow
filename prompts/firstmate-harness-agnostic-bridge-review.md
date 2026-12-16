# Review: Firstmate harness-agnostic bridge brief

Paste-back review of the external web-AI brief titled
"Context & Architecture Brief: Simplify Firstmate into a Harness- & Model-Agnostic Discord Bridge".

**Verdict:** the direction is right — one bridge, adapters for each harness, and
model-agnostic routing — but the brief is not ready to implement. It is
truncated, rests on stale facts, and misses several designs that matter for
unattended use.

## Findings

1. **Truncated output.** The brief cuts off after the section 3A JSON. The
   rest of the architecture is missing, so it cannot serve as an
   implementation brief without a full rewrite.
2. **Stale facts.** The worktree HEAD is `423d42f`, not `d6f6733`. The launcher
   on the native-orch worktree already pins `--model sonnet`; only main lacks
   it. Any plan built on those references would target the wrong tree.
3. **No approval design for headless runs.** Headless runs use a restricted
   permission profile. A blocked action needs a defined flow: end the turn
   with an `APPROVE <id>` challenge, surface Approve/Deny buttons to the owner
   only, allow one single-use approval, and re-run that turn once with an
   expanded profile. The brief does not specify this.
4. **No workdir fix for the 77k context bloat.** Starting agents without a
   neutral workdir loads project instructions and inflates the prefix by ~77k
   tokens. The default must be a neutral home directory with tiny
   `AGENTS.md`/`CLAUDE.md`; project channels bind their repo; `/cd` changes it.
5. **No per-chat queue.** Concurrent messages in one channel can interleave
   turns against the same session. Each chat needs a FIFO queue with one
   in-flight run at a time.
6. **Privacy filter must move into the bridge.** Filtering only in a CLI or
   plugin is insufficient. Every outbound Discord text — replies and posts —
   must pass through `privacy-filter.py` with fail-closed behavior (non-zero
   exit or timeout means do not post).
7. **Rollback naming.** The new unit must not reuse
   `firstmate-discord-bridge.service`; keep that unit disabled and leave the old
   plugin untouched for rollback. Use a new unit name (`jarvis-bridge.service`)
   and make the launchers mutually exclusive, because both share one bot token
   and running both causes double replies.
8. **Reuse over rewrite.** Do not rebuild the Discord channel plugin from
   scratch or keep it coupled to Firstmate. Keep the proven pieces (privacy
   filter, webhook posting) and wrap them in a small standalone bridge.
9. **Model routing commands.** Split model routing into short per-chat
   commands (`/harness`, `/model`, `/effort`, `/default`) with aliases rather
   than a single `/use`; pick sensible aliases (`1214`, `sonnet`, `opus`,
   `haiku`, `glm`); and don't make expensive or capped models the default.
10. **Codex deferred.** The `codex` adapter is on the backburner; note the
    command shape (`codex exec resume {session} {prompt} --json`) but do not
    block the first release on it.

## Decisions since review

- **Firstmate dependency dropped.** Jarvis is standalone; the old plugin is
  kept only for rollback, not extended.
- **Jarvis lives in `linux-config`** under `dot_local/share/jarvis/`, applied
  by chezmoi (`rf`).
- **1214 is the default messenger** for every chat:
  `opencode` + `opencode-go/deepseek-v4.1-flash`, effort `low`.
- **Short slash aliases** (`/h`, `/m`, `/e`, `/d`, `/n`, `/c`, `/s`, `/b`,
  `/a`, `/x`), each registered alongside its canonical command, with `!`
  fallbacks in DMs.
- **Dedicated Discord server** created empty manually, then populated by
  idempotent `jarvis setup`.
- **Firstmate forked only to preserve local commits** (Kevin's GitHub); no
  Firstmate code changes.

See `plans/jarvis-discord-bridge.md` for the implementation plan and
`docs/jarvis.md` for operator documentation.
