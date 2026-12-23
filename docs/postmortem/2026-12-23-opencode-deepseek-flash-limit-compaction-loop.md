# OpenCode DeepSeek Flash session compacted every few steps

Session `ses_d607297f6ffekGEUXyInW8QmpY` ("Swarm ai-pace-rust port") on
`opencode-go/deepseek-v4.1-flash` variant `low` ran 279 automatic compactions
while the configured model limits were capped at a 100,000-token compaction
ceiling. This report records the reviewed lookup, the OpenCode v2.6.7 source
formula, the observed session evidence, the limit change, and the verification
boundary.

- Date: 2026-12-23
- Status: verified_fix (code/config scope; fresh-session runtime not re-run)
- Root-cause confidence: confirmed
- Component: `dot_config/opencode/opencode.json` provider model limits; OpenCode v2.6.7 session compaction
- Scope: OpenCode sessions on `opencode-go/deepseek-v4.1-flash` and the related DeepSeek V4.1 Flash entries

## Symptom

The planning/work session at `/home/kevin/linux-config` compacted continually
instead of progressing in one context. `opencode session export
ses_d607297f6ffekGEUXyInW8QmpY` contains 2,361 messages, including 279
compaction messages. Every compaction is on `opencode-go/deepseek-v4.1-flash`
variant `low`, reason `auto`, status `completed`, with no compaction errors.

## Impact

Work was repeatedly summarized and context was lost every few assistant turns.
Before each compaction the context clustered around the configured 100,000-token
ceiling, and post-compaction summaries immediately rebuilt a large context.

## Lookup before remediation

- Query: `OpenCode compaction loop context limit threshold`.
- Match: `local-opencode-glm54-limit-compaction-loop` (status `verified_fix`,
  confidence `supported`).
- Applicability: OpenCode sessions on a provider model whose configured
  `limit.context` and `limit.output` are smaller than the session's base
  context, with `compaction.auto` enabled. This incident has the same shape,
  but the prior report's threshold arithmetic was inferred from usage numbers
  rather than checked in OpenCode source.
- Permanent-fix registry: `fix-search "OpenCode compaction loop context limit
  reserved output"` returned `{"fixes": []}`; no stored script applies.
- Diagnostic evidence before editing: `opencode v2.6.7` was identified on
  `~/.opencode/bin/opencode`; OpenCode v2.6.7 `packages/core/src/session/compaction.ts`
  and `context.ts` were fetched from `anomalyco/opencode`; the live and repo
  `dot_config/opencode/opencode.json` were compared byte-for-byte; the session
  export and `models.dev` catalog (`/tmp/opencode/models-api.json`) were read.

## Evidence

Session `ses_d607297f6ffekGEUXyInW8QmpY` (created 2026-12-22T19:39:34Z,
updated 2026-12-23T04:00:16Z; totals input 31,394,889, output 1,590,063,
reasoning 934,969, cache read 129,459,968). The model moved from
`zai-coding-plan/glm-5.4` to `opencode-go/deepseek-v4.1-flash` at message index
207; the first compaction at index 209 followed a previous context of 364,886
tokens and produced a 41,097-token next context from an 8,161-character
summary.

- 279 compactions total: all `model.id = deepseek-v4.1-flash`,
  `providerID = opencode-go`, variant `low`, reason `auto`, status `completed`.
- Pre-compaction context: min 67,619; median 98,011; max 108,288 tokens.
- Post-compaction context: min 27,037; median 30,214; max 46,152 tokens.
- Assistant messages between compactions: median 5; 145 of 278 gaps were at
  most 5 messages.

OpenCode v2.6.7 source (`anomalyco/opencode` tag `v2.6.7`):

- `inputWindow = min(limit.input, limit.context)` when both limits are set.
- `calculateCeiling(limit, buffer)` with `buffer = 12000` returns
  `inputWindow - 12000`, giving a ceiling of `112000 - 12000 = 100000` under
  the old `context 128000, input 112000, output 16000` config.
- `summaryRoom = max(0, inputWindow - min(16000, output))`, which was 96,000
  under the old config.
- The v2.6.7 config schema names the field `buffer`; the binary migrates the
  legacy key `reserved` to `buffer`. `compaction.reserved: 12000` is therefore
  an explicit 12,000-token buffer, not the 15% default.
- `models.dev` catalog limits: `opencode-go/deepseek-v4.1-flash` and
  `opencode/deepseek-v4.1-flash` support `context 1,000,000`,
  `output 384,000`; `opencode/deepseek-v4.1-flash-free` supports
  `context 200,000`, `output 32,000`.

## Root cause

The configured DeepSeek Flash window was much smaller than the model's real
window. With `context 128000`, `input 112000`, `output 16000` and
`reserved 12000`, OpenCode's automatic compaction ceiling was 100,000 tokens.
The session's pre-compaction contexts had median 98,011 and max 108,288, so
auto-compaction fired almost continuously. The v2.6.7 formula confirms the
threshold arithmetic previously inferred in the GLM-5.4 report.

## Remedy

Raised all configured DeepSeek V4.1 Flash entry limits in
`dot_config/opencode/opencode.json` to their real model windows and applied the
same change to `~/.config/opencode/opencode.json`:

| Model | Old context/input/output | New context/input/output |
| --- | --- | --- |
| `opencode/deepseek-v4.1-flash-free` | 128000/112000/16000 | 200000/168000/32000 |
| `opencode-go/deepseek-v4.1-flash` | 128000/112000/16000 | 1000000/616000/384000 |
| `opendesign/deepseek-v4.1-flash-eco` | 128000/112000/16000 | 1000000/616000/384000 |
| `opendesign/deepseek-v4.1-flash` | 128000/112000/16000 | 1000000/616000/384000 |

For `opencode-go/deepseek-v4.1-flash`, `inputWindow = min(616000, 1000000) =
616000`; `calculateCeiling` with the 12,000 buffer becomes
`616000 - 12000 = 604000`, and `summaryRoom` becomes `616000 - 16000 = 600000`.
The observed pre-compaction maximum 108,288 is well below the new ceiling.

## Verification

- `python3 -m json.tool dot_config/opencode/opencode.json` exited 0.
- `cmp -s dot_config/opencode/opencode.json ~/.config/opencode/opencode.json`
  exited 0 after applying both copies.
- Source formulas were read from the fetched OpenCode v2.6.7 files
  `/tmp/opencode/v2.6.7_packages_core_src_session_compaction.ts` and
  `/tmp/opencode/v2.6.7_packages_core_src_session_context.ts`.
- `python3 dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py
  check --postmortem /home/kevin/linux-config/docs/postmortem/2026-12-23-opencode-deepseek-flash-limit-compaction-loop.md`
  exited 0 with empty `errors`, `changed`, `unregistered_aliases` and
  `missing_sources`.

Not verified: a controlled runtime session under the new limits, or a
reproduction under the old limits (neither was run in this task). A fresh
session after config reload is the remaining activation check.

## Current status and next steps

`verified_fix` at the code/config scope for DeepSeek V4.1 Flash. New OpenCode
sessions read the live config and should no longer compact at ~100,000 tokens.
If a session still compacts repeatedly, check OpenCode's effective
`inputWindow`/`buffer`, the model catalog window, and `compaction` settings
before changing limits again. No permanent-fix script is registered because
the remedy is a specific config limit change, not a reusable script.
