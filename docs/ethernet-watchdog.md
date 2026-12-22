# Ethernet Internet watchdog

This document explains how to install, check, tune and remove the watchdog that
brings this machine's wired Internet back after a dropout. The watchdog probes
public ICMP and DNS every 30 seconds; when both fail it applies the same
`nmcli` restart that `restart-ethernet` performs by hand, escalates if that
does not recover, and backs off instead of looping. It keeps Tailscale, the
OpenCode mobile app and SSH reachable without someone at the keyboard.

## What it does per tick

1. Probes two public ICMP targets (Google and Cloudflare public resolvers by
   default) and DNS resolution of `www.google.com`.
2. Healthy tick: silent, no network command, failure counter reset.
3. Total outage (ICMP **and** DNS fail), escalating across ticks:
   - attempt 1: `nmcli connection down/up netplan-enp42s0` (the verified manual
     fix),
   - attempt 2: `nmcli device disconnect/connect` and reconnect,
   - attempt 3: `systemctl restart NetworkManager`,
   - after the maximum: 10-minute backoff, then start again.
4. DNS-only failure: flush resolver caches, then restart `systemd-resolved`.
   The NIC is never bounced for DNS alone.
5. Wired profile inactive while Internet works (the Wi-Fi fallback is caring
   traffic): non-disruptive `nmcli connection up`, at most once every 30
   minutes.

ICMP alone never triggers a repair, because networks that filter ICMP would
otherwise cause endless bounces.

## Install (needs sudo once)

```fish
sudo /home/kevin/linux-config/scripts/executable_install-ethernet-watchdog
```

This writes `/etc/systemd/system/ethernet-watchdog.service` and
`ethernet-watchdog.timer`, reloads systemd, enables and starts the timer. Review
the units first with `--dry-run` (it prints the units, needs no sudo and writes
nothing), use `--connection NAME` for a different wired profile, or
`--interval SECONDS` for a different period.

After install, the timer needs no password and runs as root.

## Check status and logs

```fish
/home/kevin/linux-config/scripts/executable_ethernet-watchdog --diagnose
```

```fish
sudo /home/kevin/linux-config/scripts/executable_install-ethernet-watchdog --status
```

```fish
journalctl -u ethernet-watchdog.service -n 50 --no-pager
```

Repair evidence lives in `/var/lib/ethernet-watchdog/state`
(`failures`, `last_result`, `last_attempt`, `backoff_until`). Healthy ticks stay
silent, so a non-empty journal means something happened.

## Tuning knobs

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `ETHERNET_WATCHDOG_CONNECTION` | `netplan-enp42s0` | Wired NetworkManager profile |
| `ETHERNET_WATCHDOG_TARGETS` | Google and Cloudflare public resolvers | Public ICMP targets, space-separated |
| `ETHERNET_WATCHDOG_DNS_NAME` | `www.google.com` | DNS lookup used as reachability evidence |
| `ETHERNET_WATCHDOG_VERIFY_TIMEOUT` | `20` | Seconds to wait for recovery after a repair |
| `ETHERNET_WATCHDOG_MAX_ATTEMPTS` | `3` | Ladder rungs before backoff |
| `ETHERNET_WATCHDOG_MIN_INTERVAL` | `60` | Minimum gap between repair attempts |
| `ETHERNET_WATCHDOG_BACKOFF_SECONDS` | `600` | Pause after exhausting the ladder |
| `ETHERNET_WATCHDOG_NIC_UP_INTERVAL` | `1800` | Gap between non-disruptive wired reactivations |

Set them in the service unit through a drop-in, for example:

```fish
sudo systemctl edit ethernet-watchdog.service
```

## Remove

```fish
sudo /home/kevin/linux-config/scripts/executable_install-ethernet-watchdog --uninstall
```

The state file is kept.

## Limits

- ICMP-filtering ISPs make public ICMP useless; DNS must then be the only
  outage signal, so keep `ETHERNET_WATCHDOG_DNS_NAME` resolvable.
- A repair briefly interrupts SSH and Tailscale (seconds to tens of seconds).
- The watchdog does not fix a cable, router, DHCP server or ISP failure; it
  repeats the known local remedy and backs off when that is not enough.
- The root cause of the original dropout is still unproven; see the
  [2026-12-21 postmortem](postmortem/2026-12-21-ethernet-dropout-watchdog.md).

## Tests

```fish
bash tests/test_ethernet_watchdog.sh
bash tests/test_install_ethernet_watchdog.sh
```

Both suites mock `ping`, `ip`, `nmcli`, `getent`, `resolvectl`, `systemctl` and
`journalctl`, so they never change the live network.
