## Forwarded digest review

Import invented forwarded job-alert templates into a local report. The report deduplicates provider-qualified identifiers, explains eligibility holds and binds approved evidence to the supplied employer description version.

## Acceptance and proof

Base f0137b4c7aa7f71f1754eef39dd7d22ac075b5cc. Head 2e79d8368bd47ec4722f54bfb4eceb5680f59f60. Independent of the pending source-receipt and inbox compatibility releases.

- Run the documented CLI example in docs/forwarded-intake.md. Four invented digests yielded eight occurrences, six unique IDs, two manual reviews, two exclusions and two holds. Identical replay added zero. Changing one employer description invalidated two evidence matches.
- Node 22.15 with the documented offline renderer dependencies: `node --test` passed 17/17, zero skips. Separate loopback-only verification exercised mixed management duties and ambiguous employer resolution.
- Immutable tree privacy gate passed. No connector changes or live inputs.

Charlie owns merge.
