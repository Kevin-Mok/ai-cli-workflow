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
