# OpenDesign returned transient invalid_api_key while the stored key was valid

## Symptom and impact

On 2026-12-21 at about 20:08:53 UTC, two active OpenCode v2 sessions using
OpenDesign failed within 0.55 seconds with HTTP 401
`[code=invalid_api_key] Invalid or revoked API key. Please check your key in
the dashboard.` One session (`opendesign/deepseek-v4.1-flash-eco`) failed the
prompt `send test dc msg` after 434 ms; the other
(`opendesign/deepseek-v4.1-flash`) failed its next session step and background
compaction at 20:08:54.446 UTC. Earlier steps in the same sessions had
completed successfully seconds before.

## Lookup and evidence

Postmortem lookup query
`opendesign invalid_api_key API key revoked OpenDesign Go-Plus` matched
`local-opencode-service-stale-env` (`verified_fix`, `confirmed`). That finding
is not applicable: it covers a background service missing
`OPENDESIGN_API_KEY` and `missing_api_key` / `missing or invalid authorization
header`, whereas here the service and local key were present and matched and
the provider returned `invalid_api_key`. No existing finding covered a
transient 401 for an otherwise valid OpenDesign key.

Diagnostic evidence before any remediation:

- `/proc/50107/environ` for `opencode serve --service` had
  `OPENDESIGN_API_KEY`, and its value matched the mode-600
  `~/.config/opencode/.env.local` file. The env file had not changed since
  2026-12-20 20:20:24 EST.
- `~/scripts/fix-opendesign-service --check` exited `0`, confirming the
  service was not stale.
- Direct API calls to `https://amr-link.open-design.ai/v1/models` and
  `/v1/chat/completions` returned HTTP 200 with the stored key, including five
  sequential calls and sixteen concurrent calls across
  `deepseek-v4.1-flash-eco` and `deepseek-v4.1-flash`.
- Fresh plain `opencode run -m opendesign/deepseek-v4.1-flash-eco` runs
  returned `GO-CHECK-218` and `GO-CHECK-219` with exit `0`.
- `~/.local/share/opencode/log/opencode.log` contained only the two
  near-simultaneous 401 failures around 20:08:53–54 UTC; no provider config or
  service restart preceded them.

## Cause and current status

The local cause is not present: the key in the background service matches the
stored key, the service is healthy, and the same key works on retry. The
provider-side reason for the brief 401 rejection is unproven; it is most
consistent with a transient upstream authentication rejection rather than a
revoked or stale local key. Status: workaround verified; root cause unresolved.

## Workaround and verification

When an OpenDesign session reports `invalid_api_key` while the stored key and
service match, first check the key/service state and run a fresh plain
`opencode run` smoke test before rotating the key or restarting the service.
If the smoke test succeeds, retry the failed prompt in a fresh turn/session.
Do not treat every `invalid_api_key` as the stale-service incident.

Verification: after the failures, the same service with the same key returned
HTTP 200 on direct API requests and `GO-CHECK-219` through plain
`opencode run` (exit `0`).

## Remaining limits and follow-up

This report does not prove the upstream cause or prevent recurrence. If the
401 repeats, record the exact UTC timestamps and upstream response body, and
check OpenDesign status or contact the provider before rotating the key.

## Learning

Recorded as `local-opendesign-transient-invalid-api-key` in operational drift:
distinguish `missing_api_key` from a brief `invalid_api_key` by checking the
live service environment, stored key match, direct upstream call, and plain
`opencode run` retry before attempting a service restart or key rotation.
