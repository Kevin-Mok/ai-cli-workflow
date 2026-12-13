# Postmortem: OpenCode GLM Coding Plan refused every request with error 1113

Diagnose and repair a Z.ai GLM Coding Plan that refuses every OpenCode request
with `Insufficient balance or no resource package` (code 1113) while the plan
is paid and its quota is untouched. It explains the two faults found on
2026-12-13, the fix for each, and how `zai-plan-doctor` tells them apart in
one command.

- Date: 2026-12-13
- Status: verified_fix (a Personal Coding Plan key answered HTTP 200 for
  `glm-5.4` and `glm-5.3` on the coding-plan endpoint; `opencode run -m
  zai-coding-plan/glm-5.4` completed tool calls with no 1113; `quota-axi
  --provider zai --full` reports `zai,lite,api,fresh`)
- Root-cause confidence: confirmed (key type) and confirmed (stale credential
  file)

## Symptom

Every OpenCode turn on the default model failed at once with:

```
Error: Insufficient balance or no resource package. Please recharge.
Build · GLM-5.4 · 3.0s
```

The server log (`~/.local/share/opencode/log/opencode.log`) repeated the same
cause from 21:27 to 22:10 UTC, in every session:

```
message="Failed to drain Session" cause="AI.Error: Insufficient balance or no
resource package. Please recharge." ... [cause]: AI.Error.QuotaExceeded
```

Alongside it, `quota-axi --provider zai --full` reported
`auth_required / provider_auth_rejected` even right after a successful
`opencode auth login`.

## Impact

- No Z.ai Coding Plan request succeeded from OpenCode for about 75 minutes
  after the plan was purchased.
- OpenCode sessions that stayed open on the old credential kept failing after
  the account was repaired.
- `quota-axi` showed Z.ai as unavailable, so any quota-based routing read a
  false "auth rejected" instead of the real 99% remaining.
- The stack plan recorded the outage as "on Z.ai's side", which would have
  sent the next reader to Z.ai support instead of to the key settings.

No data loss. Requests refused with 1113 are not billed.

## Evidence

All checks ran with plain `curl` against the stored key, independent of
OpenCode. Key values are omitted.

| Check | Result |
| --- | --- |
| `GET /api/monitor/usage/quota/limit` | 200, `level: lite`, 2000 and 10000 credits remaining, 0 used |
| `GET /api/biz/subscription/list` | 200, GLM Coding Lite, `status: VALID`, `paymentType: SUCCESS`, `banStatus: 0` |
| `POST /api/coding/paas/v4/chat/completions`, `glm-5.1`, `glm-5`, `glm-5.2`, `glm-5.3`, `glm-5.4`, `glm-5-turbo`, `glm-4.6` | 429, code 1113 |
| `POST /api/anthropic/v1/messages`, both header styles | 429, `[1113]` |
| `GET /api/coding/paas/v4/models` | 200, full model list including `glm-5.4` |

Three keys were stored in OpenCode during the incident, in the `credential`
table of `~/.local/share/opencode/opencode.db`:

| Stored label | Created (UTC) | Console tab | Quota | Chat |
| --- | --- | --- | --- | --- |
| Z.AI Coding Plan | 21:02 | unknown, later revoked | 1000 `身份验证失败` | 1000 |
| Z.AI Coding Plan 2 | 22:14 | Standard | 200, lite | 1113 |
| Z.AI Coding Plan 3 | 22:16 | Personal Coding Plan | 200, lite | **200** |

A wrong key type authenticates and reads the plan, so "key works" and
"plan valid" are both true while inference is refused.

## Cause

Two independent faults.

1. **Key type.** Since 2026-10-16 Z.ai issues API keys from two tabs. A key
   created under **API Keys → Standard** never draws Coding Plan quota; the
   gateway bills the cash balance, finds none, and answers 1113. Only a key
   from the **Personal Coding Plan** tab uses the plan. Both keys in use were
   Standard keys, so every model on every endpoint was refused. The same
   signature and fix are confirmed by several accounts in
   `zai-org/feedback#789`.
2. **Stale credential file.** OpenCode 2 stores credentials in
   `~/.local/share/opencode/opencode.db`. `quota-axi` 0.1.63 reads Z.ai only
   from the legacy `~/.local/share/opencode/auth.json`
   (`dist/src/providers/zai.js`, `OPENCODE_AUTH_SOURCE`). That file still held
   the revoked first key, so `quota-axi` reported `provider_auth_rejected`
   after OpenCode itself was already healthy.

## Lookup record

- Query: `zai 1113 insufficient balance coding plan` against the tracked
  postmortem-memory helper.
- Result: no matching finding. The helper also reported a pre-existing
  unrelated reciprocal-link error for `local-pipewire-stream-server-mute`,
  which is outside this incident.
- Decision: no prior remedy applied. A fresh reproducer (plain `curl` per key)
  was used instead.

## Remedy

One reusable command now performs the diagnosis and the file repair:
`dot_local/bin/executable_zai-plan-doctor`.

1. Read the active `zai-coding-plan` credential from `opencode.db`, falling
   back to the legacy `auth.json`.
2. Probe the quota endpoint and the coding-plan chat endpoint with the
   configured model, and classify the answer: `200` working, `1113` key type
   or account entitlement, `1000` revoked key.
3. `--sync` copies the active key into the legacy `auth.json` (backup first,
   mode 0600) so `quota-axi` reads the same key OpenCode uses. The key is
   never printed.

Full steps, including the console click path, are in
[docs/zai-coding-plan.md](../zai-coding-plan.md).

## Verification

- Reproducer before the fix: the Standard key answered 429 / 1113 on
  `/api/coding/paas/v4` for all seven models tried.
- Reproducer after the fix: the Personal Coding Plan key answered 200 for
  `glm-5.4` and `glm-5.3`.
- OpenCode end to end: `opencode run -m zai-coding-plan/glm-5.4` ran a session
  that called tools without a 1113.
- `quota-axi --provider zai --full` after the sync: `zai,lite,api,fresh`, two
  windows at 99%, `opencode:auth.json success`.
- Automated: `python3 -B -m unittest tests.test_zai_plan_doctor` (offline,
  fake transport) and the postmortem-memory targeted check.

## Limitations / follow-ups

- Z.ai exposes no API for a key's tab of origin, so the doctor infers key type
  from the chat answer. A Personal Coding Plan key that still answers 1113 is
  the account-entitlement bug tracked upstream and needs a Z.ai ticket with
  the failing `request_id`.
- Every later `opencode auth login` writes only to `opencode.db`, so
  `auth.json` goes stale again. Run `zai-plan-doctor --sync` after each
  re-login, or upgrade `quota-axi` once it reads the database.
- The `exhaustion` and `projected_exhaustion` lines `quota-axi` prints right
  after a first reading are one-sample estimates (`confidence: early`) and
  should be ignored.
- OpenCode sessions opened before the credential change keep the old key;
  restart OpenCode after re-authenticating.
