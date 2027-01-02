# Network connectivity

Use these reviewed findings to compare a failure with prior evidence. Check
applicability and diagnostics before choosing a remedy; keep its verification
scope and limits explicit.

## local-ethernet-internet-dropout

- Status: **activation_pending**; root-cause confidence: **supported**; verification scope: **code**.
- Symptoms: the wired NetworkManager profile stops carrying Internet traffic while the machine and LAN link stay up; public ping and DNS both fail; Tailscale, the OpenCode mobile app and SSH become unreachable until someone runs `restart-ethernet` (`sudo nmcli connection down/up netplan-enp42s0`), which restores everything immediately.
- Applicability: an Ubuntu host with a wired NetworkManager profile (`netplan-enp42s0` by default) preferred over a Wi-Fi fallback, where the manual down/up sequence reliably recovers. The trigger (DHCP lease expiry, router stall, driver link flap) is not yet proven.
- Diagnostic checks: run `scripts/executable_ethernet-watchdog --diagnose` to compare wired-active state, gateway, public ICMP and DNS. Confirm the manual `restart-ethernet` still recovers before trusting the automated repair. Collect `journalctl -u NetworkManager` and `journalctl -u ethernet-watchdog.service` around the next dropout.
- Remedy: run the stored repair `executable_fix-ethernet-internet-dropout.sh` (it delegates to `scripts/executable_ethernet-watchdog`) or install the root timer with `sudo scripts/executable_install-ethernet-watchdog`. The watchdog treats a total outage (public ICMP **and** DNS failing) as the trigger, applies the verified down/up sequence, escalates to device reconnect and then a NetworkManager restart on later ticks, backs off 10 minutes after the ladder, repairs DNS-only failures through the resolver, and never bounces the NIC on ICMP failure alone.
- Verification evidence: 10 mocked watchdog scenarios and 6 mocked installer scenarios passed, `shellcheck -S warning` was clean, and live read-only `--status`/`--diagnose`/`--check` runs reported a healthy wired link. The mocked suites do not prove the live repair path.
- Limitations: no live root timer was installed and no real dropout has been observed recovering automatically, so activation is pending. Public ICMP filtering makes DNS the only outage signal, repairs briefly interrupt SSH/Tailscale, and cable, router, DHCP or ISP failures are only retried and backed off, not fixed. Uninstall with `sudo scripts/executable_install-ethernet-watchdog --uninstall`.

Source: [2026-12-21 Ethernet dropout postmortem](../../../../docs/postmortem/2026-12-21-ethernet-dropout-watchdog.md).

## local-tailscale-serve-dead-backend-502

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: "Tailscale isn't working" while `tailscale status` and `tailscale ping` are healthy; the machine's own tailnet URL answers 502; phone previews and remote links fail on `https://<host>.<tailnet>.ts.net/`; other serve or funnel ports may still answer normally.
- Applicability: a host whose `tailscale serve` route proxies to a local port whose server process died, typically started by hand with `nohup` in an older session. The proxy outlives its backend, so the route keeps forwarding to a closed port.
- Diagnostic checks: `tailscale serve status --json` to read each proxy target; `ss -ltnp` and `curl -v http://127.0.0.1:<port>/` to confirm the target has no listener; `tailscale status`, `tailscale netcheck` and `tailscale ping <peer>` to prove the daemon, DNS, DERP and peer reachability are fine before blaming Tailscale. `tailscale ping` answering "via DERP" with "direct connection not established" is a relay note, not the failure.
- Remedy: restart the backend, then take the route over with `tailscale-serve-supervise --port <port> --exec "<backend command>" --workdir <dir> [--path <dir>] [--requires-mount <path>] [--replace]`, which writes and enables `tailscale-serve-backend-<port>.service` with `Restart=always`. `--status --json` reports health, `--dry-run` previews, `--uninstall` removes it.
- Verification evidence: 443 turned from 502 to 200 after a manual restart; the installed unit reported enabled, active and listening with a live 200; `kill -9` on the supervised backend produced a brief 502, then systemd restarted it within about 5 seconds and 443 answered 200 again; 13 mocked scenarios, `shellcheck -S warning` and `bash -n` passed.
- Limitations: the proxy answers 502 for a few seconds during each restart. Reboot survival is unverified until the next real restart. A USB-hosted backend keeps the URL down if its disk fails. A user unit needs `linger` to survive logout. The first unit attempt failed with `status=127` until `--path ~/.bun/bin` was added, because the user manager's PATH omits user tool directories.

Source: [2027-01-01 Tailscale serve dead backend postmortem](../../../../docs/postmortem/2027-01-01-tailscale-serve-dead-backend-502.md).
