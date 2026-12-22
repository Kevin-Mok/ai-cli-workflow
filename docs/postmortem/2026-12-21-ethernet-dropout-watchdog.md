# Postmortem: Ethernet Internet dropout needs a manual restart

## Symptom

The wired connection (`netplan-enp42s0`) periodically stops carrying Internet
traffic. The machine stays up and the LAN link looks fine, but nothing on the
public Internet answers and remote access through Tailscale, the OpenCode
mobile app and SSH stops working. Running `restart-ethernet` immediately
restores everything, so the failure is recoverable but only by a human at the
keyboard.

## Impact

Remote work depends on an always-on path into the machine. Every dropout
removes Tailscale, OpenCode mobile and SSH until someone runs
`restart-ethernet` locally, which is exactly the moment the machine is
unreachable.

## Evidence

- The machine has two default routes: wired `enp42s0` (metric 100) and Wi-Fi
  `wlp41s0` (metric 600). The wired connection is preferred while it works.
- `scripts/executable_restart-ethernet` and the fish `restart_ethernet` helper
  both perform `sudo nmcli connection down/up netplan-enp42s0`, so the recovered
  state comes from a fresh NetworkManager activation, not from a link or cable
  change.
- `tests/test_restart_ethernet_script.sh` pins that command sequence.
- The 2026-09-16 inspection report only covers a sandbox failure while reading
  the helper; it holds no evidence about the dropout itself.
- No prior finding in `postmortem-memory-fix` covers a recurring Ethernet
  Internet dropout, so this is a new incident class.

## Root cause

Not yet proven. The manual workaround proves the stale NetworkManager
activation/DHCP lease path is what recovers, but the trigger (upstream DHCP
lease expiry, router-side stall, or driver-level link flap without carrier
loss) is not identified. The watchdog therefore treats the manual fix as the
known remedy and records evidence for a later root-cause pass.

## Resolution

Add a root systemd watchdog that detects total Internet loss (both public ICMP
and DNS fail), so a working Wi-Fi fallback does not trigger it, and applies the
verified manual sequence automatically:

1. `nmcli connection down`/`up` on the wired connection (same as
   `restart-ethernet`), then verify reachability.
2. If still down, `nmcli device disconnect`/`connect` and reconnect.
3. If still down, restart NetworkManager.
4. If still down, back off for 10 minutes instead of looping.

DNS-only failures restart the resolver rather than the NIC. The registered
permanent fix `local-ethernet-internet-dropout` runs the same script so the
reviewed knowledge and the live service match.

## Verification

Code evidence (2026-12-21):

- `bash tests/test_ethernet_watchdog.sh` passed 10 mocked scenarios: silent
  healthy passes, the wired down/up repair with recovery, escalation across
  ticks to device reconnect and a NetworkManager restart, backoff after the
  ladder, DNS-only resolver repair with no NIC bounce, non-disruptive
  reactivation of an inactive wired profile with its own cooldown, `--check`
  reporting without changes, the non-root guard, and the registered fix
  delegating to the same script.
- `bash tests/test_install_ethernet_watchdog.sh` passed 6 mocked scenarios:
  dry-run writes nothing, install writes both units and enables the timer,
  connection and interval overrides render correctly, an invalid interval is
  rejected before writing, status queries the timer, and uninstall removes the
  units.
- `shellcheck -S warning` is clean on both scripts, both tests and the
  registered fix script; `bash -n` passes on both scripts.
- Read-only live checks passed: `--status` reported `nic_active=1`, `icmp=1`,
  `dns=1`; `--diagnose` resolved the default gateway through
  `nmcli -g GENERAL.DEVICES`; `--check` exited 0.

The root timer was installed on 2026-12-22 after the operator supplied the sudo
password. `ethernet-watchdog.timer` is enabled and active, and the oneshot
service completes a healthy no-op tick every 30 seconds. Activation stays
`activation_pending`: a real dropout has not yet been observed recovering
without a manual restart, so live repair behavior remains unproven. The tests
mock `ping`, `ip`, `nmcli`, `getent`, `resolvectl`, `systemctl` and
`journalctl`; they prove the command ladder and escalation logic, not the
physical link or the ISP.

## Follow-up

- Capture `journalctl -u NetworkManager` and the watchdog journal around the
  next real dropout to confirm whether the lease or the link flap is the
  trigger.
- Re-evaluate the ICMP target list if the ISP ever filters ICMP.
