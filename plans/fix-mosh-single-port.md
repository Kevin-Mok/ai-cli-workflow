# ExecPlan: Fix Mosh Failing On Random UDP Ports

## Summary

A Termux Mosh session connects once, then a later connection fails on a new
server UDP port such as 60003. The PC firewall was configured with
`--udp-port 60001`, while the client did not pass `--port=60001`, so Mosh asks
the server to bind a random port in `60000:61000` that the firewall blocks.

## Plan

- [x] Extend the Termux bootstrap with an optional `--mosh-port` argument that
  writes `--port=<value>` into the generated `pc-mosh` helper.
- [x] Add fixture tests for default and single-port `pc-mosh` generation.
- [x] Update Mosh setup guidance and smoke checks for single-port firewalls and
  routers.
- [x] Run focused shell tests and syntax checks.

## Review

- Root cause: host firewall was configured for UDP 60001 only, while the
  Termux client let mosh-server choose another port in 60000:61000.
- Added optional `--mosh-port` to the Termux bootstrap; generated `pc-mosh`
  passes `--port=<value>` when set and stays unchanged otherwise.
- Updated phone-access and smoke-test docs plus setup-mosh output for
  single-port firewall and router setups.
- Verification: `bash -n` on changed scripts; focused Termux and Mosh setup
  tests passed; CLI help confirmed `--mosh-port`; `git diff --check` passed.
