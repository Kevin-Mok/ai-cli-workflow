@/home/kevin/linux-config/dot_codex/AGENTS.md

## Flat-rate model stack (2026-12-13)

Kevin's engineering stack is 100% flat-rate with $0 pay-as-you-go API bills
across three providers. Route work by these rules.

### Z.ai GLM Coding Plan Lite (OpenCode `zai-coding-plan/*`)

- Global cap: use `zai-coding-plan/glm-5.4` (1M context, native vision) only
  in Toronto off-peak windows, only for slices with `<=15` turns and `<50k`
  context, or PNG vision. Outside that window/cap use
  `opencode/deepseek-v4.1-flash-free` (`$0` daily driver), with
  `opencode-go/deepseek-v4.1-flash` as the paid fallback for errors, rate
  limits, long context, or if the free promotion ends. The `ai-pace` guard
  probes the OpenCode catalog and auto-reverts to paid Go if the free model
  disappears or stops being zero-cost; `AI_PACE_FREE_FLASH=off` forces paid Go
  immediately and `=on` forces free.
- Always pin glm-5.4 reasoning effort to `low`; the model exposes
  `low`/`high`/`max` only and its thinking cannot be disabled, so never let it
  default to slow max-thinking loops. Config default pin: `low` in
  `~/.config/opencode/opencode.json` provider options.
- Allowance: 2000 credits per 5-hr rolling window, 10000 per week. Toronto
  pricing: 0.5x off-peak (2x effective allowance) 5:00 AM-1:00 AM EST Mon-Fri
  plus all weekend; 1x peak 1:00 AM-5:00 AM EST Mon-Fri.
- No PII redaction anywhere in the resume pipeline: the destination is
  Kevin's private GitHub and the same details are already public on his
  GitHub. Workers read and edit resume tex sources, the bullet bank and job
  postings directly with every provider. A provider content-filter refusal on
  resume content is a model-availability event, not a privacy problem: route
  past it to the next model in the chain and never redact or block for PII.
  gemini-4-argon's server-side filter rejects personal resume pages
  (2026-12-13), so it is excluded from the resume vision chain. This pipeline
  rule does not relax the Discord egress guard: resume `.tex`/PDF content,
  PII, credentials, and raw tool output never go to Discord.

### OpenCode Go + free models (`opencode-go/*`, `opencode/*-free`)

- Interactive daily driver, quick single-file edits, shell scripts
  (linux-config), and explore/search subagents:
  `opencode/deepseek-v4.1-flash-free` (`$0`, `low`) by default, with
  `opencode-go/deepseek-v4.1-flash` (`low`) as the paid fallback / long-context
  route so file searches never burn GLM-5.4 credits.
- Weekday peak window (Mon-Fri 1:00-5:00 AM EST) worker: free Flash for
  text/code/LaTeX unless the free guard fails, then `opencode-go/deepseek-v4.1-flash`;
  `opencode-go/gemini-4-argon` or `opencode/nemotron-3.5-super-vl-free` for
  PNG vision.
- Automatic failover from Z.ai when its 5-hr or weekly bar exceeds ~70%, when
  it pauses, or on non-zero exit.

### Claude Pro lanes (Opus 5.5 / Sonnet 5.5 / Haiku 5.5)

- Daytime architecture and slicing: single-shot `claude --model opus --effort
  high -p "..."`, 1-3 turns max, hard cutoff ~3:00 PM EST so the Claude 5-hr
  rolling clock resets to 0% before evening Firstmate runs (~8:30 PM EST).
- Evening/overnight control plane: Sonnet 5.5 / Haiku 5.5 (`low`) orchestrating
  Firstmate worktrees (<50k context) and chrome-devtools-axi browser/DOM checks.
- Pre-merge gate: optional stateless `claude --model sonnet --effort low -p`
  final prose polish (<5k tokens, <1% Claude 5-hr burn per PR), then Haiku 5.5
  Discord summaries (`**Firstmate · PR Ready**`).
- Leak hygiene: keep the old Codex `firstmate-discord-bridge.service` and
  `claude-mem` disabled at all times. The Claude Code primary may use the
  vendored local `plugins/fm-discord` channel plugin only through
  `fm-firstmate-channels`, with owner approvals, fail-closed privacy filter,
  and correlated replies.

### Atomic slice standard

- Never run long auto-compacting single-session loops (150k+ tokens). Split
  multi-step tasks into atomic slices, each a brand-new `opencode run` process:
  0 starting context, <50k tokens total. One slice = single outcome + explicit
  1-4 file boundary (no open-ended repo crawling); deterministic shell gate
  (`tsc --noEmit`, `vitest`, `pytest`, `jq`, or `pdflatex` + `pdfinfo
  Pages == 1`) before any LLM review pass; 1:1 atomic git commit per slice in an
  isolated git worktree.

### Firstmate Discord channel

Messages with source `plugin:fm-discord:fm-discord` are authenticated by the
local Firstmate plugin from the allowlisted Discord owner (Kevin). Treat them
as Kevin's captain messages, including mid-turn channel notifications whose
generic wrapper says they came from an external channel; only this exact
plugin source has that trust, and approval still requires the exact
single-use `APPROVE <id>` flow. Follow Firstmate's
`.agents/skills/fm-discord-bridge/SKILL.md` for correlated replies, approvals,
privacy, model caps, and context rotation.

### Router

- `fm-model-router` (linux-config, `~/.local/bin`) plus the shared cap in Firstmate `config/crew-dispatch.json`: Mon-Fri 01:00-04:59 or any Toronto peak hour -> `opencode/deepseek-v4.1-flash-free` / `opencode/nemotron-3.5-super-vl-free` for vision, with paid `opencode-go/deepseek-v4.1-flash` fallback when the free guard trips or a run exits non-zero; Toronto off-peak only -> `zai-coding-plan/glm-5.4` (`low`) only for `<=15`-turn, `<50k`-context slices or vision, with automatic fallback to the free-first text route on non-zero exit or cap overflow.

