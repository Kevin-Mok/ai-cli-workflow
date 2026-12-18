# Privacy gate private user-info sources

Implement `forbidden_literal_sources` so the privacy gate and history auditor
block real Jarvis user IDs and memory values loaded from private local files
without copying them into tracked policy or echoing them in diagnostics.

## Scope and contract

- Scanner `load_rules` validates `forbidden_literal_sources` and returns a
  normalized `sources` tuple. Structural errors raise `AuditError` with generic
  messages.
- Scanner `expand_literal_sources` expands sources once per check/audit call and
  appends literal tuples with a whitespace-collapse flag. `kind: keys` reads
  object keys at a RFC 6901 JSON pointer from a file. `kind: fields` reads
  string values and arrays of strings under listed field names in every
  `*.json` below a directory, skipping values shorter than `min_length`, and
  matches case-insensitively after whitespace collapse. Both scan blobs, commit
  messages, and identities.
- Fail closed with exit 2 on missing path, group/other permission bits,
  malformed JSON, malformed spec, relative path, or a path inside the
  repository. Messages never echo paths or contents.
- Gate reports the source category `private_user_info` by name, never allows it
  in `privacy_gate_approvals.json`, and sanitizes it to `<private-user-info>`.
- Live private rules (applied after chat rollout): two sources for
  `~/.config/jarvis/users.json` keys and `~/.local/state/jarvis/memory/` fields,
  plus private path globs `**/.config/jarvis/**` and
  `**/.local/state/jarvis/**`.

## Checklist

- [x] Add source validation, expansion, and whitespace/case matching to the
  shared scanner; expand in history audit.
- [x] Expand sources in gate rule loading and match collapsed fields in
  categories, value review, and sanitize redaction.
- [x] Add `private_user_info` as its own safe category, non-approvable, with a
  sanitize placeholder and `PLACEHOLDERS` row.
- [x] Add disposable tests: keys block, fields block with whitespace/case and
  `min_length`, array fields, commit-message pre-push block, every fail-closed
  case exit 2 with no leak, `--details` category, sanitize placeholder, history
  auditor expansion.
- [x] Document private policy and smoke checks.
- [x] Run focused and broader privacy suites; record evidence.

## Evidence

- `python3 -m unittest tests.test_audit_public_history tests.test_pre_commit_privacy_gate tests.test_privacy_gate_sanitize`
  passes except the two known unrelated failures
  (`test_public_path_approval_cannot_override_private_path_rule` and
  `test_reviewed_recovery_document_edits_allow_public_content_only`, both due
  to the pre-existing reviewed recovery fixture hash mismatch).
- New tests pass: source keys, source fields/min_length/array/whitespace,
  commit-message pre-push, fail-closed source cases, sanitize placeholder, and
  history auditor source expansion.
