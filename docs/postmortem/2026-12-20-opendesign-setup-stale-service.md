# OpenDesign setup passed with --standalone while plain opencode run failed

## Symptom and impact

On 2026-12-20 `./scripts/setup-opendesign.sh` reported success for the
OpenDesign Go-Plus setup, but a subsequent plain
`opencode run -m opendesign/deepseek-v4.1-flash-eco ...` exited `1` with
`Error: [code=missing_api_key] missing or invalid authorization header`.
The setup output was also noisy during model validation:
`opencode models opendesign` printed `Unexpected positional argument:
"opendesign"` plus help before listing the `opendesign/*` models.

## Lookup and evidence

Postmortem lookup query `opencode missing_api_key background service` found no
matching finding; the closest result was `firstmate-opencode-v2-plugin-port`,
which is unrelated to environment propagation. The running process list
showed `/home/kevin/.opencode/bin/opencode serve --service` started before the
key was exported and therefore without `OPENDESIGN_API_KEY`. The setup script
detected `missing_api_key` from the normal `opencode run`, suppressed that
failure, retried with `opencode --standalone run`, and printed
`Background service lacks OPENDESIGN_API_KEY; retrying with --standalone.`,
which masked the persistent stale-service state for normal usage.

## Cause and remedy

OpenCode v2.6.5 routes plain `opencode run` through its long-running background
service, which kept the environment from before `.env.local` was sourced. The
standalone retry created a private server with the current environment and
therefore passed, but did not repair the normal path. The setup script now
runs `opencode service restart` after storing the key and merging the provider
so the background service inherits `OPENDESIGN_API_KEY`, then validates models
with plain `opencode models` and filters `^opendesign/` without passing a
positional provider argument. The standalone retry remains only as a documented
fallback.

## Verification

- Setup and ai-pace regressions passed:
  `python3 -m unittest tests.test_setup_opendesign tests.test_ai_pace_lanes -q`
  returned `Ran 108 tests ... OK`.
- After restarting the background service from a shell with
  `OPENDESIGN_API_KEY` sourced, plain `opencode run -m
  opendesign/deepseek-v4.1-flash-eco "Reply with only GO-CHECK-218. Do not
  use tools."` printed `GO-CHECK-218` and exited `0`.
- Post-fix interactive script execution from inside this OpenCode-hosted agent
  session was interrupted when the shared service restarted; unit tests cover
  the full script order and the direct service-restart plus plain smoke check
  verified the repaired runtime path.

## Recurrence and autofix (2026-12-21)

- Recurs when the background service starts without the key after login or a
  shell/environment change. A user session failed with
  `[code=missing_api_key]` while `opendesign/deepseek-v4.1-flash-eco` was
  selected. Live `opencode serve --service` pid `4376` had no
  `OPENDESIGN_API_KEY` in `/proc/<pid>/environ`, and plain `opencode run`
  exited `1`. Restarting the service from a shell with the key loaded gave
  pid `50107`; plain smoke returned `GO-CHECK-218` with exit `0`.
- Added `scripts/executable_fix-opendesign-service`: detects running
  `opencode serve --service` pids missing `OPENDESIGN_API_KEY`, loads the key
  from `~/.config/opencode/.env.local` or the environment, and restarts the
  service. `--check` reports stale service without changing it; `--quiet`
  suppresses healthy output; missing key fails with an actionable error.
- The fish `opencode` wrapper now calls the autofix quietly before launching
  OpenCode whenever `.env.local` exists. `OPENCODE_AUTOFIX_DISABLE=1` opts out.
- Verification: `python3 -m unittest tests.test_fix_opendesign_service -q`
  passed 7 tests covering healthy/stale/check/missing-key/quiet paths and
  wrapper ordering/opt-out; `tests.test_setup_opendesign` and
  `tests.test_opencode_wrapper_sync` also passed; live
  `fix-opendesign-service --check` exited `0` against the restarted service.

## Remaining limits and follow-up

Restarting the shared background service can interrupt commands running inside
an OpenCode-hosted session; run setup or the autofix from a normal terminal.
Automatic repair runs through the fish `opencode` wrapper, so direct binary
invocations outside that shell still rely on `setup-opendesign.sh` or manual
`fix-opendesign-service`. Existing active OpenCode sessions should be reopened
after restart if they need the new provider.

## Learning

Recorded as `local-opencode-service-stale-env` in operational drift: when a
provider credential is added to the environment of a long-running OpenCode v2
service, restart that service and verify the plain normal-path command, not
only a private `--standalone` server.
