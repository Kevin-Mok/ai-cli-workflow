# Z.ai GLM Coding Plan in OpenCode

Set up and repair the Z.ai GLM Coding Plan in OpenCode so `glm-5.4` answers.
The plan needs three things to agree: a key from the **Personal Coding Plan**
tab, the coding-plan endpoint (OpenCode's built-in `zai-coding-plan` provider
already uses it), and a legacy `auth.json` that `quota-axi` can read. One
command checks all three and repairs the file.

## Check or repair in one command

```bash
zai-plan-doctor
```

Expected when healthy (values vary):

```
🔑 Z.ai Coding Plan doctor - model glm-5.4
ℹ️ Credential: opencode.db "Z.AI Coding Plan 3" (first and last characters of the key)
⏳ Asking the quota endpoint…
✅ Plan "lite" is readable - 5 hour-window: 1861 of 2000 credits left, 1 week-window: 9861 of 10000 credits left (resets 2026-12-14 03:17 UTC, 2026-12-20 21:00 UTC)
⏳ Sending a 4-token test message to glm-5.4…
✅ glm-5.4 answers on the coding-plan endpoint (HTTP 200).
```

The run is read-only and never prints the key. It costs four output tokens.

- `zai-plan-doctor --sync` copies the active key into the legacy `auth.json`
  that `quota-axi` reads, after writing a `auth.json.bak.<timestamp>` backup.
  Run it after every `opencode auth login`.
- `zai-plan-doctor --plain` (or `CLI_PLAIN=1`) prints ASCII output.
- `zai-plan-doctor --json` prints one JSON object for scripts.
- `zai-plan-doctor --details` adds the raw provider answers.
- `zai-plan-doctor --model glm-5.3` probes another model; the default is the
  `model` in `~/.config/opencode/opencode.json`.

Exit status: 0 the plan answers, 1 a fault was found, 2 a usage error.

## Check quota (5h, daily pace, weekly)

```bash
zai-quota
```

Wraps `quota-axi --provider zai --full --json` into an aligned Toronto-time view
with bars, time-pace markers, off-peak/peak window status, and 30% failover
headroom. Z.ai enforces two limits (`5h limit` and `Weekly`); the `Daily` row is
explicitly derived as `weekly remaining / remaining days` (capped at the
remaining balance during the final 24 hours).

- `zai-quota --compact` (`-1`) prints one summary line.
- `zai-quota --used` shows `% used` instead of `% left` on the 5h and weekly bars.
- `zai-quota --details` appends source, credential attempts, exact pace metrics,
  and early/stale accuracy notes.
- `zai-quota --watch` (optional seconds, default 60, min 10) refreshes live.
- `zai-quota --plain` (or `CLI_PLAIN=1`) prints pure ASCII; `NO_COLOR=1` keeps
  emoji without ANSI colors; `zai-quota --json` prints machine-readable JSON.
- `zai-quota --input -` reads piped `quota-axi --full --json`; `--provider <name>`
  renders other `quota-axi` providers with the same layout.

Exit status: 0 quota displayed, 1 provider or input error, 2 usage error.

## First-time setup

1. Buy the plan in the Z.ai console (GLM Coding Lite or higher).
2. Open the API key page and switch to the **Personal Coding Plan** tab. The
   default **Standard** tab is the wrong one: a Standard key authenticates and
   reads the plan but never draws plan quota.
3. Add an API key there and copy it at once; the console shows it only once.
4. Store it in OpenCode:

   ```bash
   opencode auth login
   ```

   Choose **Z.AI Coding Plan** and paste the key.

5. Verify and sync the legacy file:

   ```bash
   zai-plan-doctor --sync
   ```

6. Restart any OpenCode session that was already open; it keeps the old
   credential.

`~/.config/opencode/opencode.json` (repo source
`dot_config/opencode/opencode.json`) defaults to paid OpenCode Go DeepSeek
Flash;
Z.ai `glm-5.4` is the off-peak worker route. Start OpenCode, or pick the model
for one run:

```bash
opencode run -m zai-coding-plan/glm-5.4 "reply with exactly: pong"
```

## What each failure means

| Answer from the doctor | Meaning | Fix |
| --- | --- | --- |
| ❌ `Insufficient balance or no resource package` (code 1113) | The key is not a Personal Coding Plan key, or the account entitlement is missing | Create a key under **API Keys → Personal Coding Plan**, then `opencode auth login`. If that key still fails, send Z.ai support the `request_id` |
| ❌ `The provider rejected the key` (code 1000) | The key was revoked or mistyped | `opencode auth login`, then `zai-plan-doctor --sync` |
| ❌ `No zai-coding-plan credential` | OpenCode has no stored key | `opencode auth login` |
| ⚠️ `Legacy auth.json holds a different key` | OpenCode uses `opencode.db`; `quota-axi` reads `auth.json` and sees an old key | `zai-plan-doctor --sync` |
| ✅ 200 in the doctor, `1113` in OpenCode | The session opened before the credential change | Restart OpenCode |

## Why the quota can look healthy while chat fails

Three endpoints disagree by design. `quota-axi`, the plan page and
`/api/monitor/usage/quota/limit` report the **account's allowance**. The chat
endpoint reports whether **this key** may draw on it. A Standard key therefore
shows a full plan and a refused request at the same time. Judge the plan by a
chat completion, never by the quota meter.

Background and evidence: [the 2026-12-13 postmortem](postmortem/2026-12-13-zai-coding-plan-1113.md).
