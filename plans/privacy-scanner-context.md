# Reduce contextual privacy scanner false positives

Teach the shared history and push scanner to distinguish public test and code syntax from private data, then replace the temporary Firstmate file approvals with those shared rules.

## Scope and decisions

- Put context recognition in the shared detector. Use the same predicates in candidate scans, exact-value review, and sanitization.
- Recognize explicit version syntax, source and transport syntax, reserved test data, and individually reviewed public identities or synthetic fixture values independently of path. Retain findings for unknown addresses, network endpoints, and credential-shaped values.
- Remove only the 33 temporary Firstmate file approvals. Preserve earlier policy, private literal and path restrictions, and pre-existing edits.
- Validate on disposable Git repos and the frozen Firstmate candidate before updating the live hook bundle. Existing hook wrappers and preserved prior hooks remain in place.

## Implementation and verification

- [x] Capture the active repository status and copy the touched scanner sources into an isolated temporary workspace.
- [x] Reproduce all 33 findings against the exact Firstmate tree without its temporary entries. Reproduce detector failures for Git and code syntax, version strings, and an unquoted runtime value lookup.
- [x] Update the shared detector and use it in scan, review, and sanitize paths.
- [x] Verify positive and negative cases, the audit suite, outgoing-history fixtures, and residual findings on the immutable Firstmate candidate without the temporary entries.
- [x] Verify the live push checker after replacing the source scanner and installed scanner copy. Preserve existing hook wrappers.

## Risk and rollback

An overbroad context rule could ignore an actual secret or network identifier. Regression fixtures place private-shaped content near allowed syntax and check that explicit private rules take precedence. A snapshot of the prior files is retained locally so the policy bundle can be restored without replacing unrelated work.

The staged detector resolved 32 of 33 findings through shared context rules. One email finding remains in an attribution test using human-style vendor addresses. The candidate requires separate fixture handling before publication.
