# Privacy-review regression fixture baseline mismatch

The new exact-value mode passed its defining tests, but the broader privacy suite encountered two existing reviewed-document fixture failures.
Keep those failures separate from the new output mode and preserve the pre-existing approval-policy edits.

## Evidence and current status

- Full privacy-gate suite: 63 tests, two failures, both asserting reviewed fixture content changed.
- Failing tests: test_public_path_approval_cannot_override_private_path_rule and test_reviewed_recovery_document_edits_allow_public_content_only.
- The fixture compares a pre-existing dirty reviewed-policy hash with an indexed source blob before exercising the gate.
- The new value-mode tests pass, and the sanitizer/history suites pass.
- No approval hash, index, or unrelated source was changed to make the fixture pass.
- Status: unresolved baseline mismatch; original HEAD gate reproduces the same two fixture/hash failures; report separately.

## Lookup and learning

Read canonical incident-memory guidance before investigating.
The prior privacy incident already separates unchanged baseline failures from a safe candidate; no scanner bypass or policy weakening follows.
No new general remedy is proposed: reconcile reviewed source/hash ownership only in its own scope.

Verification: original HEAD gate reproduced both failures with the unchanged local policy and index; no new value-mode implementation was present in that control.

## Installed entry point validation

The installed wrapper returned scanner unavailable (exit 2) during activation verification.
The module was identical to original HEAD before activation, but it searches for executable_audit-public-history while chezmoi installs audit-public-history.
The installed-path dependency naming mismatch also exists in bundle installation.
This is separate from the two baseline fixture failures.
A disposable installed-layout regression now reproduces the import failure; preserve all local policy and hook configuration while correcting only filename resolution.

Resolution of installed-entry-point issue: resolve both source-prefixed and chezmoi-installed scanner/entry filenames when loading and bundling.
The installed-layout regression observed RED (exit 2) then GREEN, including bundle installation in a disposable repository.
The actual installed privacy-gate now returns exit 1 with 25 flags and 84 exact-value records for Firstmate.
The two independent reviewed-document baseline failures remain unresolved; final gate suite is 66 tests, 64 pass and those same two fail.
No real credential or third-party authentication was used for verification.
