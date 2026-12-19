# OpenCode remote pairing hung after service start and phone hit a safebrowse TLS block

This report explains why `opencode pair --remote` produced no link and why the
OpenCode phone app then failed with `SSLException` when connecting to the remote
tunnel URL. It records the stale service-config load, the local safe-browse
interception of `*.opentunnel.xyz`, and what remains unverified.

- Date: 2026-12-19
- Status: verified_fix for the stale service config; verified_workaround for the phone pairing network block (2026-12-19)
- Root-cause confidence: confirmed
- Component: OpenCode 2.6.4 background service; OpenTunnel remote pairing; local safe-browse network filter
- Scope: Remote pairing from this machine and the OpenCode app (0.9.2)

## Symptom

`opencode pair --remote` hung without printing a connect link even with debug
logging. After a manual service restart it printed a remote link, but the
OpenCode app then failed during Pair with:

```text
SSLException · https://<route>.<tunnel>.opentunnel.xyz:443
Couldn’t reach the OpenCode server
```

## Impact

The phone app could not pair with this machine through the remote tunnel URL.
Local pairing link generation worked.

## Evidence

- The background service PID 448623 started at `2026-12-18T20:25:21-05:00`
  (01:25:21Z). `~/.config/opencode/service.json` containing the remote route
  was written at `2026-12-18T20:25:23-05:00` (01:25:23Z), two seconds later.
- Local `/api/info` returned only `http://127.0.0.1:49374`; it had no tunnel URL,
  so `pair --remote` kept polling until its timeout.
- A throwaway service using the same saved config and tunnel data returned
  `https://<route>.<tunnel>.opentunnel.xyz` in `/api/info`, showing the tunnel
  profile and edge worked when loaded by a fresh server process.
- `opencode service restart` started PID 599394 at `2026-12-18T20:37:18-05:00`.
  Local `/api/info` then included the remote URL and `opencode pair --remote`
  printed the pairing link.
- The tunnel API reported the tunnel state as `offline` before the restart.
- From this machine, HTTPS to `*.opentunnel.xyz` returned
  `OpenSSL/3.0.13: error:0A00010B:SSL routines::wrong version number`, and raw
  TLS traffic received bytes beginning with `0xff` instead of a TLS record.
- Plain HTTP with a wildcard `*.opentunnel.xyz` `Host` header returned
  `302 Found` to `https://www.safebrowse.io/warn.html?...`. The same block
  appeared when connecting to Cloudflare's IP with that wildcard `Host`/SNI,
  proving a host/SNI-based local filter rather than a DNS-only failure.
- `check-host.net` HTTPS checks from three external nodes received
  `401 Unauthorized` from the tunnel URL at the resolved edge address; TCP 443
  checks succeeded. The tunnel edge and OpenCode server were reachable outside
  this network.
- Postmortem-memory lookup query
  `opentunnel pair remote tunnel SSL wrong version safebrowse` returned no
  applicable reviewed finding; diagnosis used local logs, `openssl`, `curl`,
  the tunnel API, and external checks.

## Root cause

1. The background service started before the remote config was written, so its
   in-memory state never started the tunnel effect. `pair --remote` waited for a
   URL the old process would not publish.
2. The local network's safe-browse filter intercepts `*.opentunnel.xyz` by HTTP
   `Host`/TLS SNI and returns a warning redirect or non-TLS bytes. The phone on
   the same network hit the same block and reported it as `SSLException`.

## Remedy

- Restart the service after pairing config changes so the server loads the
  remote route and publishes the tunnel URL. Verified by the remote URL in
  `/api/info` and link output from `opencode pair --remote`.
- For the app block, bypass or disable the local safe-browse filter: use
  cellular/VPN on the phone, disable Advanced Security / Safe Browsing, or
  whitelist `*.opentunnel.xyz`. A local-network pairing URL is a fallback if
  remote access is not required.

## Verification

- After `opencode service restart`, authenticated `/api/info` returned both
  `http://127.0.0.1:49374` and the remote tunnel URL.
- `opencode pair --remote` printed a one-time remote `auth/connect` link.
- External HTTPS check from three countries returned `401 Unauthorized` from
  the OpenCode server; local plain-HTTP check with `Host: foo.opentunnel.xyz`
  redirected to `safebrowse.io`.
- Root `https://opentunnel.xyz/` returned `200`, while a tunnel subdomain and
  even a nonexistent `foo.<tunnel>.opentunnel.xyz` subdomain returned the
  safebrowse `302`; the filter blocks wildcard subdomains, not the root domain.
- User confirmed the phone pairing works after the network-bypass guidance
  (2026-12-19). The exact bypass method used on the phone was not recorded.

## Resolution

The fix is on the client network, not the OpenCode server: pair from a network
or device path that is not subject to the safe-browse interception of
`*.opentunnel.xyz` (cellular/VPN, filter allowlist or disabled Advanced
Security). The service restart and tunnel URL remain required on the server.

## Current status and follow-up

Workaround confirmed working by the user. No server-side change is needed.
If pairing fails again on the filtered network, check the exact tunnel
subdomain rather than the root `opentunnel.xyz` domain.
