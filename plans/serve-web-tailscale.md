# serve-web tailnet preview flags

## Purpose and observable outcome

`serve-web` starts any local web project on a free port bound to `0.0.0.0` and
prints both the loopback URL and the tailnet URL
(`http://<tailscale-ip>:<port>`), then proves the tailnet URL answers.
`--no-tailscale` (or a loopback `--host`) keeps it local-only.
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

- Tailnet preview is the default: bind `0.0.0.0`, print the loopback `Open` URL
  (wildcard maps to `127.0.0.1`) and prove the tailnet URL answers.
- `--no-tailscale`, a loopback `--host`, or a loopback `SERVE_WEB_HOST` disables
  the phone line without failing the run.
- `--tailscale-serve` keeps the wildcard bind and adds `tailscale serve --bg`,
  which proxies from localhost; it may combine with `--no-tailscale`.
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
- [x] Make untagged `serve-web` bind `0.0.0.0` and print the verified tailnet
      URL by default; add `--no-tailscale` and loopback-host opt-out.
- [x] Run `refresh-config`, then smoke `serve-web` on a real built app and curl
      the local and tailnet URLs.
- [x] Commit, push.

## Risks

- `tailscale serve --bg` edits live serve mappings; only the explicit flag does
  it, and `--dry-run` never does.
- Machines without Tailscale: the default run warns and keeps serving locally.
- Binding `0.0.0.0` by default exposes the port on every local interface; the
  loopback URL stays the one printed as `Open`.
