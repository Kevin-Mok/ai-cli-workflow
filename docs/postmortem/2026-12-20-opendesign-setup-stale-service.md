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

## Remaining limits and follow-up

Restarting the shared background service can interrupt commands running inside
an OpenCode-hosted session; run setup from a normal terminal. Existing active
OpenCode sessions should be reopened after setup if they need the new provider.

## Learning

Recorded as `local-opencode-service-stale-env` in operational drift: when a
provider credential is added to the environment of a long-running OpenCode v2
service, restart that service and verify the plain normal-path command, not
only a private `--standalone` server.
