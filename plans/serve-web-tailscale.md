# serve-web tailnet preview flags

## Purpose and observable outcome

`serve-web --tailscale` starts any local web project on a free port bound to
`0.0.0.0` and prints both the local URL and the tailnet URL
(`http://<tailscale-ip>:<port>`), then proves the tailnet URL answers.
`--tailscale-serve` additionally runs `tailscale serve --bg <port>` and prints
the tailnet HTTPS URL. Observable outcome: a phone on the same tailnet opens the
printed URL and gets the app's real status, not `000`.

## Scope

- `dot_local/bin/executable_serve-web` — add `--tailscale` and
  `--tailscale-serve`, tailnet discovery, reachability probe, JSON fields.
- `tests/test_serve_web.py` — flag parsing, wildcard bind plan, loopback refusal.
- `README.md`, `references/cli-and-shell.md`, `docs/smoke-tests.md` — usage.
- Non-goals: replacing `tailscale-preview/scripts/preview.py` (its skill stays
  the phone-preview guide); changing `--init`; any `tailscale serve` mutation
  outside the explicit opt-in flag.

## Settled decisions

- `--tailscale` implies `--host 0.0.0.0`; an explicit loopback `--host` is a
  usage error (exit 2) because the phone could never reach it.
- `--tailscale-serve` alone keeps the default loopback bind; `tailscale serve`
  proxies from localhost. Both flags may be combined.
- Tailnet IPv4 comes from `tailscale ip -4`; the HTTPS name comes from
  `tailscale status --json` `Self.DNSName`.
- Reachability is probed up to 30 s (dev servers need time to boot); a missing
  answer warns, it does not fail the server. `--json` prints the planned URLs
  once and skips the human probe.
- Exit codes stay 0/2/3/130.

## Checklist

- [x] Add flags, help text, and validation.
- [x] Add tailnet discovery, URL announcement, `tailscale serve`, probe.
- [x] Add regression tests; run the suite.
- [x] Update README, CLI rules, smoke test.
- [x] Run `refresh-config`, then smoke `serve-web --tailscale` on a real built
      app and curl the tailnet URL.
- [x] Commit, push.

## Risks

- `tailscale serve --bg` edits live serve mappings; only the explicit flag does
  it, and `--dry-run` never does.
- Machines without Tailscale: `--tailscale` warns and keeps serving locally.
