# OpenCode plan session compacted every step and ended with no output

This report explains why one OpenCode planning session produced no result:
the model's configured context and output limits were too small for the
session, so automatic compaction ran on almost every step and one summary was
cut off. It records the evidence, the config fix that resolved it, and how to
recognize the pattern with `opencode session export`.

- Date: 2026-12-18
- Status: verified_fix (2026-12-18)
- Root-cause confidence: supported
- Component: `dot_config/opencode/opencode.json` provider model limits; OpenCode 2.6.4 session compaction
- Scope: OpenCode sessions on `zai-coding-plan/glm-5.4`

## Symptom

Session `ses_d756c7900ffeiKG0cYkCWI2mst` (title "SaucyBot tweet embeds in
Jarvis", agent `plan`, model `zai-coding-plan/glm-5.4` variant `high`,
directory `/home/kevin/linux-config`) ran from 14:14:14 to 14:21:34 on
2026-12-18. It wrote 76 characters of assistant text and never returned the
requested prompt.

## Impact

The user's request (a metaprompt for porting SaucyBot's tweet embed feature
into Jarvis) was not delivered. Four compactions ran in seven minutes, three
of them automatic. One automatic compaction failed, and the session then
reported `idle` with outcome `failed`.

## Lookup before remediation

- Query: `compaction summary reached the output token limit retry loop no output`.
- Matches: `ext-delayed-guest-password-readiness` and
  `local-ai-pace-free-table-token-regression` (score 3, unrelated subsystems).
- Applicability: no applicable reviewed finding. Diagnosis used the session
  export and the config history instead.

## Evidence (2026-12-18)

Source: `opencode session export ses_d756c7900ffeiKG0cYkCWI2mst` and the
session tables in `~/.local/share/opencode/opencode.db`.

- 12 messages: 1 user, 4 assistant, 4 compaction, 1 synthetic, 2 idle.
- The user message held 909 characters and 4 inline screenshots (648,924
  base64 characters).
- 12 tool calls: 6 `skill`, 3 `read`, 1 each of `shell`, `grep`, `webfetch`.
- Compactions: 14:14:22 auto, completed; 14:15:06 auto, completed; 14:15:42
  auto, failed with `compaction.failed: Compaction summary reached the output
  token limit`; 14:20:31 manual, completed.
- Idle outcomes: `failed` at 14:16:51 with the same error, then `succeeded` at
  14:21:34 with no deliverable.
- Tokens: input 70,061; output 5,618; reasoning 18,552; cache read 121,856.
- The first compaction followed a step that used 24,989 input tokens.
- The failed compaction used 1,118 output and 6,882 reasoning tokens: 8,000 in
  total. The three successful ones used 4,195, 3,179, and 7,404.
- Before commit `0ea5860`, `zai-coding-plan/glm-5.4` had `limit` context 48,000,
  input 40,000, output 8,000. `compaction` was `auto: true`, `prune: true`,
  `reserved: 12000`.
- Commit `0ea5860` (2026-12-18 14:22:47, "fix(opencode): raise GLM-5.4
  planning limits") changed that `limit` to context 1,000,000, input 872,000,
  output 128,000.
- A second defect in the same session: it read the user's term `rea` as the
  SaucyBot source repository. `rea` is https://github.com/morluto/rea; SaucyBot
  is `Sn0wCrack/saucybot-discord`.

## Root cause

The configured limits were smaller than the session's steady-state context.
The system prompt plus `AGENTS.md` cost about 18,500 tokens before any work,
and the first step reached 24,989. With `reserved` 12,000 and output 8,000, the
usable window was about 28,000 tokens, so auto-compaction fired on nearly
every step once skill output was added.

The compaction summary shares the model's 8,000-token output limit. The `high`
reasoning variant spent 6,882 of those tokens on reasoning, the summary was
cut off at the limit, and the turn failed.

The screenshots were not required for the loop. They added about 2,900 tokens
(24,054 against 21,145 in the paired check below), while the base context
alone sat within about 3,000 tokens of the threshold.

The threshold arithmetic is inferred from the usage numbers and the config
values. It was not checked against the OpenCode source, which is why
confidence is `supported` and not `confirmed`.

## Remedy

- Raise the provider model limits to the real model window. Commit `0ea5860`
  did this for `zai-coding-plan/glm-5.4`.
- Re-run the task in a fresh session after the config reload. Session
  `ses_d75631ea8ffeRo22M3WvYOVsjB` re-ran the same request on the same model
  and variant and delivered the prompt.
- Define the misread term. `AGENTS.md` now carries the line
  `` `rea` means https://github.com/morluto/rea (REA: Reverse Engineer Anything). ``

## Verification

- `git show 0ea5860 -- dot_config/opencode/opencode.json` shows the three
  changed limit lines.
- Session tables for `ses_d75631ea8ffeRo22M3WvYOVsjB`: 39 assistant messages
  and 0 compaction messages. Tokens: input 203,794; output 19,842; reasoning
  58,957; cache read 3,584,960. Average context per step was about 99,000
  tokens, which the old 48,000 limit could not hold.
- Paired throwaway check under the fixed config (archived sessions
  `ses_d754f350cffeaKru6n5olGtHv6` with the same 4 images and
  `ses_d754f1491ffeShnLZqfKrdahvE` without): one no-tool step each, no
  compaction in either, input 24,054 against 21,145. Both sit below the old
  threshold, so this check does not isolate the images' role.
- The installed `~/.codex/AGENTS.md` is a symlink to the repository file, so
  the glossary line is live without a deploy step.

Not verified: a controlled reproduction under the old limits (it would need
the live config reverted) and the exact compaction threshold formula in
OpenCode.

## Current status and next steps

`verified_fix` at runtime scope for `zai-coding-plan/glm-5.4`. The summary
cutoff can still recur on any model whose `limit.output` is small while a
reasoning variant is active, among them `opencode-go/glm-5.4` (context 64,000,
output 12,000) and `zai-coding-plan/glm-5.3` (context 48,000, output 8,000).
Decide whether to raise those limits or keep plan sessions off them. No change
was made to them here.
