# Privacy scanner matched public fixture and code syntax

The shared privacy scanner blocked an upstream integration on public test data and code syntax. This report records the reproduced cases and how the scanner is being corrected without per-file exceptions.

## Symptom and impact

The exact Firstmate candidate produced 33 findings when its temporary file approvals were removed: 20 email, five IP, six credential and two provider-token findings. Credential cases were reviewed synthetic test values or an expression that reads a generated test password. The IP-shaped values were software versions. The email matches included public bot identities, reserved test domains, and source or transport syntax.

## Cause and evidence

The detector categorized regex matches without surrounding syntax. The exact-value review also passed just the matching bytes back into the detector, losing useful surrounding context. The sanitizer had separate email and IP rules.

The postmortem-memory lookup matched `local-privacy-reviewed-content-approvals`. That earlier procedure protects existing reviews with exact paths, bytes, and categories. This episode has a separate requirement to recognize recurring syntax without re-approving individual files. RED on the frozen tree reproduced all 33 findings. Standalone tests also reproduced independent failures for code/transport syntax, version strings, and an unquoted expression.

## Resolution and verification

Use shared context predicates in normal scanning, local value review, and sanitization. Validate matching examples and closely adjacent private-shaped values in disposable Git repos before installing the shared scanner and removing the temporary file approvals.

The replacement removes all 33 temporary file approvals. Shared context rules resolved 32 of those findings on the exact merged tree. One attribution test still fails the gate because it contains human-style addresses on real vendor domains. Focused regression tests cover neighboring private values, moved public fixture data, and explicit private rules.
