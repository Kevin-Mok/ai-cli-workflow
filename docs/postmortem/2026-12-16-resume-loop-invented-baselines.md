# Résumé loop author invented metric baselines

## Symptom

The first full live `fm-resume-e2e --loop` run (draft PR #28, closed) passed all six checks, but the author slice
added comparison baselines and scope wording such as "vs. expanded navigation" and "vs. per-component edits".
Neither phrase exists in the bullet bank.

## Impact

Unsupported résumé claims in a local working copy. Nothing was submitted and `resume.tex` never left the machine.

## Evidence

- `grep -ci` on the bank: 0 hits for "expanded", "per-component", "validated quer" and "single-service".
- The bank's "would verify" lines are suggestions for unmeasured metrics, not facts.
- The reviewer asked for baseline qualifiers; the author prompt did not say what counts as a supported one.
- A verbatim-bank-wording gate is not viable: 0 of 11 approved revision 13 bullets match bank wording exactly.

## Cause

The author prompt allowed "claims and numbers found in bank.md or already in resume.tex" but did not name
baselines or scope qualifiers as claims.

## Fix

The author prompt now treats every baseline or scope qualifier as a claim, rejects bank suggestions as evidence,
and asks for `baseline not in bank` in `answers.md` instead.

## Status

Verified workaround (prompt guard, not a deterministic gate). Replaying the author slice on the same review and source
added none of the invented phrases, kept every percentage, passed the one-page gate and answered "baseline not in
bank" where no fact existed. One replay with one model; a model can still ignore the rule, so compare `resume.tex`
before using a loop revision.

## Also seen

An interrupted earlier run closed its draft PR but left the `e2e-loop-20261216-174713` branch. The branch was
deleted by hand. Cause unconfirmed (the interrupt may have stopped the cleanup trap between its two commands);
unresolved. Check with `gh api repos/OWNER/REPO/git/matching-refs/heads/e2e-loop`.

## Lookup

`postmortem_memory.py search` for "model invented unsupported metric baseline resume claim fabrication" and
"cleanup trap interrupted left remote branch": no applicable finding.
