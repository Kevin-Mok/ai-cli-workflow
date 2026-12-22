# ExecPlan: Auto-Recover Dropped Ethernet with an Internet Watchdog

## Overview

This plan adds a root systemd watchdog that detects total Internet loss on this
machine (ICMP to public targets and DNS resolution both fail), restarts the
wired NetworkManager connection that `restart-ethernet` already fixes by hand,
escalates to a device reconnect and then a NetworkManager restart when that
does not recover, and backs off instead of looping. It exists so Tailscale,
the OpenCode mobile app and SSH stay reachable without a human running
`restart-ethernet`.

## Scope

- New root-run checker/repair script in `scripts/`.
- New idempotent installer for a systemd service and timer in `scripts/`.
- New mocked regression test in `tests/`.
- Operator doc, smoke-test entry and a living postmortem.
- Reviewed knowledge: new reference section, ledger finding, report hash and a
  registered permanent fix beside the skill.

Out of scope: changing DHCP, router config, secondary/Wi-Fi routing policy,
ICMP-blocked-network tuning beyond documented env knobs, and automatic
notification delivery.

## Assumptions

1. The wired connection stays `netplan-enp42s0` and is currently the preferred
   default route; the Wi-Fi fallback keeps Internet reachable during a wired
   outage, so the watchdog acts only on loss of both ICMP and DNS.
2. `nmcli connection down`/`up` requires root, so the durable service runs as
   root and the one-shot installer is run once with `sudo`.
3. A repair may briefly interrupt SSH/Tailscale, which is acceptable because
   the alternative is a permanent outage until a human intervenes.
4. ICMP alone is not a safe outage signal, so DNS resolution counts as
   reachability and only dual failure triggers a repair.

## Decision

- One pass per timer tick (30s) keeps crash recovery and rate limiting simple;
  state lives in `/var/lib/ethernet-watchdog/state` and is validated on load.
- Escalation ladder: wired connection down/up (existing manual fix), then
  device disconnect/connect, then NetworkManager restart, then a 10-minute
  backoff. A repair that works resets the counter.
- DNS-only failures restart the resolver instead of the NIC; wired-inactive
  while Internet works is repaired with a non-disruptive `connection up`.
- The registered permanent fix delegates to the same script so the reviewed
  knowledge and the live service cannot drift.

## Steps

- [x] Write the mocked regression test and observe RED.
- [x] Add an installer dry-run test that writes nothing and touches no service.
- [x] Implement `scripts/executable_ethernet-watchdog`.
- [x] Implement `scripts/executable_install-ethernet-watchdog` (no live
      activation during this task unless the user asks).
- [x] Run the test green, `bash -n`, and ShellCheck if available.
- [x] Confirm live read-only `--status`, `--diagnose` and `--check` work.
- [x] Add `docs/ethernet-watchdog.md` and a `docs/smoke-tests.md` entry.
- [x] Write `docs/postmortem/2026-12-21-ethernet-dropout-watchdog.md`.
- [x] Add the reference finding, ledger report/finding, and register the fix.
- [x] Run the postmortem helper `check --postmortem`, `fix-list` and
      `fix-search`.
- [x] Refresh configuration for the new tracked files, then commit and push.
- [x] Fix the deployed installer sibling-path failure and add its 7th scenario.
- [x] Install the root timer once with `sudo`; it is enabled and active.
- [ ] Observe a real dropout recovering without a manual restart; until then
      activation is pending.

## Risks and mitigation

- False positives bounce a healthy link: dual ICMP+DNS evidence, per-minute
  rate limit, escalating ladder, and a hard backoff bound the damage.
- Root service path drift: installer resolves the absolute repo script path and
  refuses to install when it is missing.
- Timer overlap: `flock` skips a tick that is still running.
- Unbounded logs: healthy ticks stay silent; only failures and repairs log.

## Verification

- `bash tests/test_ethernet_watchdog.sh` (mocked, no live network changes).
- `bash -n` on both scripts and `shellcheck` when installed.
- `python3 -B dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py check --postmortem <report>`.
- `... fix-list` shows the new entry with its script and scope.
- Live activation stays `activation_pending` until the user runs the installer
  and a real outage is observed.

## Review

Implemented on 2026-12-21 with test-first evidence.

- The mocked suite forced the design detail that read-only modes must never
  require root, and that `nmcli` read queries must stay out of the change log.
- The live pass found that `ip route show default dev <profile>` is wrong: the
  profile name is not a device. Gateway discovery now resolves the device with
  `nmcli -g GENERAL.DEVICES` and falls back to the global default route.
- Escalation state is committed before the reachability wait, so a crash or a
  timeout mid-repair still advances the ladder instead of replaying attempt 1.
- The registered fix delegates to the same watchdog rather than copying it, so
  knowledge and the live timer cannot drift. It refuses to repair without root
  and prints the exact `sudo` command, while read-only queries stay unprivileged.
- Remaining risk: the live repair path is unproven until the timer is installed
  with `sudo` and a real dropout is observed.
