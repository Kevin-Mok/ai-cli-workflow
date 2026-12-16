# Private review envelope — one job/variant PR

- Job/prior source canonical ID, actual eligibility state, variant ID; reviewer is Charlie, implementer is Firstmate.
- PR number/URL and latest head SHA; revision index, prior reviewed head, open blocker IDs, current ask.
- Baseline and new scores; strongest change and proof ID; remaining gap or hold.
- Exact current official description, résumé PDF, preview and ATS text: absolute local paths and SHA-256 for each. Attach approved evidence mapping, one-page/layout check command and output. Store these in the private local case directory, not in the PR or its messages.
- For each blocker: original concern, exact changed line/position, evidence and what was retested; preserve original if worse. Commit the sanitized recipe or proof summary, push the same PR, repeat with new head.
- Charlie-only disposition: CHANGES_REQUESTED with precise next fix; HOLD with missing evidence; ACCEPTED with exact PR head and local artifact hashes, proof date and why this is a better résumé for that job. A head/source/PDF change invalidates acceptance. Do not merge or send as an application on the strength of this receipt.
