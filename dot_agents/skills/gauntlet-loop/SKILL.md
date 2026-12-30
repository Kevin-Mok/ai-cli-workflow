---
name: gauntlet-loop
description: Use for a gauntlet loop or hill climb to improve a prompt, workflow or implementation across scored cases.
---

# Gauntlet loop

Run the same challenge set against successive versions. Start each trial from the best verified version.

1. **Freeze the experiment.** Reuse the project runner and representative cases, including known failures. Reserve unseen cases for the end. Define the objective, direction, minimum meaningful gain, hard requirements and trial budget before scoring. For subjective work, use a fixed rubric and blind pairwise comparisons. If no budget is given, cap cheap local trials at three. Check authorization before spending money or repeating external writes.
2. **Establish the baseline.** Save the original and record settings, per-case results and aggregate score. Keep inputs, judge, seeds and resources comparable. Treat missing or broken runs as incomplete. If the evaluator changes, restart the comparison.
3. **Climb.** Pick a recurring failure or bottleneck. Predict how changing one factor will help, then rerun the full tuning set. Compare against the current best per case. Repeat noisy comparisons within budget. Keep only a clear gain meeting the threshold and every hard requirement. On a tie, regression beyond allowed limits or inconclusive result, discard only that trial's edits. Log the change, scores and decision.
4. **Stop** at the target, budget limit or two consecutive trials without a win. Compare the winner and original once on the untouched holdout. If validation fails, retain the original and report the discrepancy. Never tune against revealed holdout results. Without a holdout, label gains provisional.

Return the retained version, baseline and final scores, case regressions, trial decisions, stop reason and enough evidence to replay the comparison.
