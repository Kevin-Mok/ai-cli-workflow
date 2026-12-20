# Antigravity CLI Headless Runner

`agy-runner` lets you use Google's Antigravity CLI (`agy`) as a bounded,
non-interactive worker from scripts and local workflows. In short, it checks
that `agy` is installed, logged in, exposes a Gemini Helium model, and has quota
left; then it runs one prompt through `agy -p`, parses the JSON or streaming
result, and either prints the answer or hands off to the next provider in the
routing chain. You do not need to extract OAuth tokens or configure a raw Gemini
API backend.

## Prerequisites

1. Install Antigravity CLI so `agy` is on `PATH`, or run the official
   installer: `curl -fsSL https://antigravity.google/cli/install.sh | bash`.
2. Sign in interactively with `agy login`, then verify with
   `agy login --status` (exit `0` means authenticated).
3. Confirm the model list includes Gemini Helium with `agy models`. If the CLI
   lacks the Helium models or `agy usage --json`, run `agy update`.

The runner fails with actionable instructions when `agy` is missing,
unauthenticated, or missing the requested model; it never reads or exports
credentials.

## One-Command Setup And Live Capture

Run `scripts/executable_setup-agy-runner --install --login --yes` to install
and authenticate `agy`, capture live model/quota/smoke payloads in a private
directory (default `~/.cache/agy-runner/live-<UTC>`), and run both the raw
`agy` smoke and `agy-runner --smoke --plain`. The script writes a
`handoff-prompt.md` with the captured payloads so a web or coding agent can
reconcile parser fixtures with live output.

Useful flags:

- `--install`, `--login`, `--no-browser`, `--update`, and `--yes` gate explicit
  mutations; `--login` uses `--no-browser` automatically without a display.
- `--write-settings` creates starter `permissions.allow` rules only when
  `~/.gemini/antigravity-cli/settings.json` is absent; existing settings are
  never overwritten.
- `--capture-dir`, `--timeout`, `--json`, `--quiet`, `--plain`, and `--dry-run`
  control capture output and non-mutating previews.

The script warns when AppArmor restricts unprivileged user namespaces without
`/etc/apparmor.d/agy` (check before trusting `--sandbox`), when no session
D-Bus/keyring is detected (set `AGY_CLI_FORCE_FILE_TOKEN_STORAGE=1` if login or
unlock loops), and when `agy usage --json` is unavailable (expected in API-key
mode). It also passes `AGY_CLI_DISABLE_AUTO_UPDATE=true` to child calls unless
the caller overrides it; run `--update` explicitly to upgrade.

## Usage

```bash
# Default model and 10-minute print timeout
agy-runner "Summarize the failing tests in tests/test_agy_runner.py"

# Multi-file refactors or harder debugging
agy-runner --model gemini-helium-xhigh --print-timeout 20m "Refactor parser.py"

# Streaming events are still reduced to the terminal result response
agy-runner --output-format stream-json "Explain this stack trace"

# Restricted terminal execution for untrusted repositories
agy-runner --sandbox "Propose the smallest safe fix"

# Exact smoke prompt
agy-runner --smoke --plain
```

Pipe the prompt with `--prompt -` is not supported; pass text positionally or
with `--prompt "TEXT"`. Prompt text is never written to the outcome log.

Defaults and guardrails:

- `--model gemini-helium-high`; use `gemini-helium-xhigh` when a task spans
  multiple files or needs deeper debugging. Avoid `gemini-helium-low` on
  unfamiliar codebases.
- `--print-timeout 10m` is forwarded to `agy --print-timeout` so hung runs abort.
  The wrapper also enforces an outer deadline of the parsed timeout plus 60
  seconds and prints a stderr heartbeat every 15 seconds
  (`AGY_RUNNER_HEARTBEAT` overrides the interval).
- `--output-format json` (default) expects one JSON object with `status`,
  `response`, and metadata such as `conversation_id`, `error`,
  `duration_seconds`, `num_turns`, and `usage`. `stream-json` reads NDJSON
  `init`/`step_update` lines and uses the terminal `result` event.
- Terminal statuses `SUCCESS`, `ERROR`, `CANCELED`, `INTERRUPTED`, `INVALID`,
  `WAITING`, and `RUNNING` are recognized; only `SUCCESS` counts as a completed
  answer. The wrapper never passes `--dangerously-skip-permissions`.
- `--details` prints captured stderr/detail on errors; `--plain` or
  `CLI_PLAIN=1` removes emoji decoration.

## Quota Check And Failover

Before a normal run (but not `--smoke`), the wrapper calls
`agy usage --json`. If usage exits non-zero, reports a non-`SUCCESS` status,
contains exhausted/unavailable text, or shows remaining quota at or below
`--quota-threshold` (default `10`), it does not call `agy -p`. Nested quota
buckets under `groups[].buckets[]` are supported, including numeric
`remaining_fraction`; `reset_time` is optional. The same failover path runs
when `agy` times out, exits non-zero, returns an unparseable envelope, or
reports a non-`SUCCESS` status.

The default fallback is `fm-model-router --run -- <prompt>`, which continues the
existing provider chain. Use `--fallback-cmd 'command {prompt}'` for an explicit
fallback (`{prompt}` is shell-quoted), `--no-quota-check` to skip the usage
probe, or `--no-fallback` to return the error directly. Outcomes are appended as
content-free JSON lines to `~/.cache/agy-runner/outcomes.jsonl` (`--log PATH` or
`AGY_RUNNER_LOG` overrides the path), including fallback start/result or
fallback-unavailable events.

## Quota Visibility In ai-pace

When `agy` is installed and signed in, `quota-axi --json` includes a provider
`agy` entry with normalized windows such as `gemini_5h`, `gemini_weekly`,
`claude_gpt_5h`, `claude_gpt_weekly`, `gemini_argon_5h`,
`gemini_argon_weekly`, or `model:*`. `ai-pace` renders these as a read-only
`Antigravity` lane (best for `Helium worker`, use now `gemini-helium-high`).
It does not auto-switch routing roles. Early-cycle `projectionConfidence:
"early"` pace projections use an elapsed-time floor (one day for multi-day
windows) instead of extrapolating a few minutes: a nearly unused weekly window
stays non-throttled, while real early burn such as 30% used in under an hour
shows pace and can throttle the lane. When
`agy` is absent or unauthenticated, `quota-axi` returns empty windows, and
`ai-pace` hides the lane without fake quota or throttle alerts.

Check the lane directly:

```bash
quota-axi --provider agy --full --json
ai-pace --once --plain --details
python3 -B -m unittest tests.test_ai_pace_agy -v
```

## Scoped Permissions

Do not use blanket permission bypass. For routine non-sandbox work, keep
Antigravity's permissions narrow in `~/.gemini/antigravity-cli/settings.json`
and add only the commands or paths a task needs. For example:

```json
{
  "permissions": {
    "allow": [
      "command(git)",
      "write_file(/tmp/build-output)"
    ]
  }
}
```

Use command regexes such as `command(regex:^pytest\\b)` only when the exact
argument surface is safe. For untrusted edits, pass `--sandbox` or supply a
session override with `--settings '{"permissions":{"allow":[...]}}'`.
Before running on private repository diffs, review Antigravity's interactions
data-collection opt-out in its settings and confirm the selected preference.

## Verification

Offline tests use a fake `agy` on `PATH`:

```bash
python3 -B -m unittest tests.test_agy_runner tests.test_agy_setup -v
```

Preview live setup without changing anything:

```bash
scripts/executable_setup-agy-runner --dry-run --install --plain
```

Live checks require an installed, authenticated `agy`:

```bash
scripts/executable_setup-agy-runner --login --yes
agy -p "Reply with exactly: OK" --model gemini-helium-high --output-format json
agy-runner --smoke --plain
```

The raw command must exit `0` with JSON status `SUCCESS`; `agy-runner` must
print `OK` and exit `0`. The setup script runs both and records private
payloads, warnings, and the handoff prompt.
