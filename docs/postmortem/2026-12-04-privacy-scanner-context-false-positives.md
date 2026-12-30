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

## Follow-up, 2026-12-30: code-span remotes and license notices

A Bond push was blocked by four matches that are public metadata, not personal
addresses: three scp-style GitHub remotes quoted in code spans in `AGENTS.md`,
`plans/bond.md` and `.harness/bond/progress.md`, and the upstream bc7enc16
license copyright line naming its author with an address in angle brackets.

- The address regex consumed the wrapping code-span quote as its one-character
  local part, so the transport rule never matched the scp-style remote.
  `is_safe_email_match` now compares the address after any leading quote that is
  not itself the whole local part, and the transport delimiter class includes a
  backtick.
- A copyright notice in a license or credit line is public attribution text, like
  the author metadata the gate already permits. An address passes only when the
  same line says "copyright", the address sits inside `<...>`, and the rest of the
  line is attribution. A contact address and an address without its angle brackets
  still flag.
- A credential regex stops at the opening bracket of a code expression, so
  `password = authority.group("password")` yielded a call prefix. A dotted callee
  immediately before an open paren now counts as source syntax; a quoted secret
  after the same key still flags.
- Regression tests: `test_privacy_gate_contexts.py` covers the code-span remote,
  the license notice and the dotted call prefix; 7 tests pass. The broad privacy
  suites show the same two known reviewed-recovery fixture failures as before.
- The installed gate snapshot was refreshed with `scripts/executable_privacy-gate install`;
  `status` reads "active (scanner current)" and the Bond worktree now passes `check`.
