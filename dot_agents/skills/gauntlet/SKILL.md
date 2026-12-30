---
name: gauntlet
description: Use for a gauntlet or hill climb across scored cases. Evaluate, then optimize unless asked to evaluate only.
---

# Gauntlet

With `$gauntlet`, score the target across cases, then automatically hill climb from the best verified version. If the target is unclear, ask what to evaluate.

**Evaluate only** ends at the baseline. Read just the target and tuning inputs. Do not open holdout files, edit anything or run optimization trials. Verify per-case outputs against expected results before reporting the score, failures and likely improvements. Stop here.

1. **Freeze the experiment.** Reuse the project runner and representative cases, including known failures. Reserve unseen cases for the end. Define the objective, direction, minimum meaningful gain, hard requirements and trial budget before scoring. For subjective work, use a fixed rubric and blind pairwise comparisons. If no budget is given, cap cheap local trials at three. Check authorization before spending money or repeating external writes.
2. **Establish the baseline.** Save the original and record settings, per-case results and aggregate score. Keep inputs, judge, seeds and resources comparable. Treat missing or broken runs as incomplete. If the evaluator changes, restart the comparison.
3. **Climb.** Pick a recurring failure or bottleneck. Predict how changing one factor will help, then rerun the full tuning set. Compare against the current best per case. Repeat noisy comparisons within budget. Keep only a clear gain meeting the threshold and every hard requirement. On a tie, unacceptable regression or inconclusive result, discard only that trial's edits. Log the change, scores and decision.
4. **Stop** at the target, budget limit or two consecutive trials without a win. If no trial won, retain the original. Otherwise compare the winner and original once on the untouched holdout. If validation fails, retain the original and report the discrepancy. Never tune against revealed holdout results. Without a holdout, label gains provisional.

Return the retained version, baseline and final scores, case regressions, trial decisions, stop reason and enough evidence to replay the comparison.
