# Postmortem: Tailscale "not working" was a dead serve backend (502)

## Symptom

Kevin reported "my tailscale isn't working" on 2027-01-01. The Tailscale daemon
itself was healthy; the machine's own tailnet URL answered **502**. Every phone
preview and remote link through `https://ubuntu-h7.taila22a4e.ts.net/` failed
while `tailscale status` looked normal.

## Impact

The default tailnet URL is the entry point for phone previews, mobile data
access and remote work. A 502 there reads as "tailscale is broken" even though
the tunnel, DNS, DERP and node reachability were all fine, so the misfiled
symptom sent the first minutes of triage at the wrong layer.

## Lookup record

- Queries: `tailscale`, `serve`, `502`, `proxy`, `dead backend`, and
  `tailscale serve 502 stale proxy dead backend`. No matching finding; the
  helper returned only three pre-existing ledger contract errors, so this is a
  new incident class.
- Closest reviewed guidance: `local-ethernet-internet-dropout`
  (`references/network-connectivity.md`), which covers total Internet loss with
  public ICMP and DNS both failing. Not applicable: here the Internet, DNS and
  the Tailscale control path all worked, so no NIC bounce was warranted.
- Decision: diagnose the serve layer directly, keeping the daemon as a control.

## Evidence

Control (daemon healthy):

- `tailscaled` 1.106.6 active, backend `Running`, `TUN: true`, node
  `ubuntu-h7` (tailnet address withheld).
- `tailscale netcheck`: UDP true, IPv4 a public IPv4 address, PortMapping
  UPnP, nearest DERP Toronto 19.9ms.
- `tailscale ping pixel-9`: pong via DERP(tor) 43ms and 50ms; direct connection
  not established, so that peer rides the relay.

Failure (serve layer):

- `tailscale serve status --json`: 443 → `http://127.0.0.1:8787`, 8443 →
  `:4318` (the only funnel entry), 8444 → `:8793`.
- `curl https://ubuntu-h7.taila22a4e.ts.net/` → `502`; `:8443` → `404`;
  `:8444` → `200`.
- `ss -ltnp`: nothing on 8787, `curl` to it failed with `Failed to connect to
  127.0.0.1 port 8787`. Ports 4318 (node) and 8793 (burn) were listening.
- Fish history line `sudo tailscale serve --bg 8787` at 2026-12-19 21:32 came
  from `/mnt/usb-8tb/discord-archive/scripts/remote-access.sh`, which runs
  `tailscale serve --bg 8787` then starts the backend with a bare
  `nohup scripts/run.sh serve --port 8787`. Its `logs/serve.log` ended at
  `listening on http://127.0.0.1:8787`; the process was gone.

## Root cause

Confirmed. A `tailscale serve --bg` route outlives the process it proxies. The
8787 backend was started by hand with `nohup`, had no supervisor, and died, so
the persistent 443 proxy kept forwarding to a closed port and answered 502. The
daemon was never the failing component.

## Remedy

1. Immediate: restart the backend from
   `/mnt/usb-8tb/discord-archive` (`scripts/run.sh serve --port 8787`), which
   turned 443 from 502 into 200 with no serve reconfiguration.
2. Durable: `tailscale-serve-supervise` (registered permanent fix
   `local-tailscale-serve-dead-backend-502`) writes a user unit,
   `tailscale-serve-backend-8787.service`, with `Restart=always`,
   `RequiresMountsFor=/mnt/usb-8tb`, `WantedBy=default.target` and an explicit
   `PATH` that includes `~/.bun/bin`. `--replace` hands a stray `nohup` listener
   to the unit instead of requiring a manual kill.

The first unit attempt failed with `status=127` because the user manager's PATH
has no `bun`; the `--path` option exists because of that observed failure, and
its absence is why the script now renders `Environment=PATH`.

## Verification

Runtime evidence, 2027-01-01:

- Before: 443 `502`, no listener on 8787.
- After the manual restart: 443 `200`, 8444 `200`, 8443 unchanged `404` (that
  node app answers 404 at `/`, pre-existing and unrelated).
- `tests/test_tailscale_serve_supervise.sh` passes 13 mocked scenarios: help,
  unknown flag 2, missing/bad `--port` 2, quoted `--exec` 2, dry-run writes
  nothing, install writes `Restart=always` plus `default.target` and calls
  `enable --now`, `--plain` has no emoji, `--status --json` parses healthy and
  dead, an occupied port needs `--replace`, `--replace` stops the stray pid,
  and `--uninstall` removes the unit.
- `shellcheck -S warning` and `bash -n` are clean on the script.
- Live: install exited 0, `--status --json` reported
  `{"enabled":"enabled","active":"active","listening":true}`, 443 `200`.
- Crash drill: `kill -9` on the supervised backend produced a brief `502`,
  systemd restarted it within ~5s, the listener returned and 443 answered `200`
  again.

## Remaining limits

- A restart is not instantaneous: the proxy answers 502 for a few seconds after
  a crash until the backend rebinds.
- Reboot survival is not observed yet; the unit is enabled with `linger=yes`,
  but no restart has been performed since installing it.
- The backend depends on `/mnt/usb-8tb`. If that USB disk fails, the unit waits
  on the mount and the tailnet URL stays down.
- `:8443` (the public funnel) still 404s at `/` because the app behind it has no
  root route; that is a separate, pre-existing surface.

## Follow-up

- After the next real reboot, re-run
  `tailscale-serve-supervise --port 8787 --status --json` to close the
  reboot-survival gap.
- A dead serve backend has no owner of its own: consider a read-only sweep that
  compares every `tailscale serve` proxy port with its listener and warns when
  one is dead.
- pixel-9 connects only through DERP despite UPnP succeeding; investigate the
  direct path separately.
