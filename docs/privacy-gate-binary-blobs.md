# Privacy gate binary blob handling

The privacy gate scans tracked blobs, including Git LFS payloads. Short text
patterns such as `EMAIL_RE` and the IPv4 rule also match random byte runs inside
compressed media (GIF, PNG, WebP), so emote images produced findings for
`email` and `ip_address` with no real address behind them.

`privacy_gate.blob_categories()` now drops those text-only categories when
`scanner.is_binary_content()` sees a NUL byte in the first 8000 bytes, matching
Git's own text/binary heuristic.

## What still flags in binary blobs

- Literal rules from `forbidden_literals` and `forbidden_literal_sources` stay
  authoritative, so a real secret embedded in an image is still caught.
- `credential`, `provider_token`, `private_key`, `sensitive_path` and
  `home_path` keep their normal binary scanning.
- The same bytes in a text blob still flag `email` and `ip_address`.

Reviewed fixtures can still be approved per file in
`scripts/privacy_gate_approvals.json`; any byte edit invalidates the approval.

## Verification

```
python3 -m pytest tests/test_privacy_gate_contexts.py -q
python3 scripts/executable_privacy-gate --repo <repo> check
```
