# Infer the next Night card

When an initial plan or one source is exhausted, restart from the approved
outcome, not from a preset task count. Leave permissions, clock, quota and
one-lane limits unchanged. Use existing inputs; do not widen access.

1. **Read the durable state.** Open the approved plan, last proof, queue and
   current checkout. Update stale status from actual receipts. Keep stable card
   or requisition IDs to avoid redoing attempts.
2. **Rank two different actions.** Prefer finishing an already verified
   deliverable or fixing a reproduced defect affecting that deliverable. Next,
   try a distinct authorized source. If external access or Git delivery is
   blocked, switch to an independent offline card. Prefer high outcome value,
   no human dependency, a clear pass test and a small reversible step.
3. **Take one card.** Record source/ID, outcome, prerequisite, pass check and
   fallback. Do not admit an untestable card. When the tool fails or a source
   comes up empty, record what happened and pivot; do not retry by rephrasing
   the same attempt.
4. **Close the loop.** Mark a card done only with evidence. The product lead
   reads the artifact or reruns its check independently; that review can
   create the next card. A status line or extra tokens is not evidence.
5. **Refill or explain why not.** Before DONE, log which *distinct* avenues
   were checked, why remaining cards do not fit, and the actual stop reason.
   An open useful card means NEXT. A real budget, time or ownership stop wins
   even with ready cards. Record an observable wait, not an assumed one.

## Patterns adapted from public GitHub work

- [MrCoder's overnight skill](https://gist.github.com/MrCoder/e0cbe9e8f696566650697b2af63918de):
  switch work sources when a label, plan or tracker runs dry; vet every
  replacement. We do not adopt its access discovery or unattended grants.
- [Ralph](https://github.com/iannuttall/ralph): store stable story IDs,
  acceptance blocks and status on disk; carry out one card rather than losing
  context between passes. We do not add a second runner or auto-reopen tasks
  solely because their receipts are old.
- [Anthropic's long-running agent harness](https://github.com/anthropics/cwc-long-running-agents):
  evidence before PASS and independent review inform the next card. Charlie
  supplies the review instead of launching a second model lane.
- [OpenAI Codex goal continuation](https://github.com/openai/codex/blob/main/codex-rs/ext/goal/templates/goals/continuation.md):
  keep the real goal unchanged; distinguish progress, a verified live wait,
  and no progress. An observation timeout is not permission to restart.

These are design references, not installed dependencies, shell instructions,
or additional authority.
