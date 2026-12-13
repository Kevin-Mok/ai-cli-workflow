# Night skill validation failures

## Symptom and impact

The night-skill change hit admission validation failures: appended
`docs/skill-admissions.md` evidence reached 20,833 bytes against a 20,000-byte
limit, and six of seven assertions failed. A test agent also tried Python
`--help` on the Bash README gate and received `SyntaxError`; the corrected Bash
invocation exited 0.

## Evidence and status

The oversized evidence was moved into `plans/night-manual-interventions.md` and
the ledger entry shortened. Concurrent unrelated cost changes briefly raised
the ledger to 20,009 bytes; its owner resolved those entries, and this task's
scores were rounded to six digits. Final ledger size is 19,966 bytes. Fresh
admission validation passed 7/7 (exit 0; `/tmp/night-final-checks-skill-admissions.log`).
Privacy checks passed 8/8; trigger evaluation passed 46/51. The README gate
passed when invoked with Bash. No assertions were weakened.

## Next steps

The admission budget and assertions now pass. The unrelated concurrent edits
were resolved by their owner and were not reverted or rewritten in this task.
