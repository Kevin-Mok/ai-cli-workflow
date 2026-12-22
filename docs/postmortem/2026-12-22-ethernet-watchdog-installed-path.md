# Ethernet watchdog installer fails from the deployed front door

## Symptom

After the watchdog commit, the deployed installer was run from its chezmoi
target:

```console
$ /home/kevin/scripts/install-ethernet-watchdog --status
❌ FAIL: missing executable watchdog script: /home/kevin/scripts/executable_ethernet_watchdog
```

The repository copy at `/home/kevin/linux-config/scripts/executable_install-ethernet-watchdog`
worked because its sibling source file still carries the `executable_` prefix.
The deployed copy is `/home/kevin/scripts/ethernet-watchdog`, without that
prefix, so the derived path did not exist.

## Impact

The documented one-command install still worked from the repository, but the
installed front door failed before any unit was written. A later refresh could
therefore leave an operator with an installer that cannot find its watchdog.
No live timer was installed, so no service behavior changed.

## Evidence

- Deployed target pair: `/home/kevin/scripts/install-ethernet-watchdog` and
  `/home/kevin/scripts/ethernet-watchdog`.
- Failure text: `missing executable watchdog script:
  /home/kevin/scripts/executable_ethernet_watchdog`.
- Cause: `watchdog="${repo_root}/scripts/executable_ethernet_watchdog"` assumed
  the source-layout filename in every layout.
- RED regression: the new deployed-layout scenario in
  `tests/test_install_ethernet_watchdog.sh` failed with the same message before
  the fix.

## Root Cause

Chezmoi deploys `scripts/executable_ethernet-watchdog` as
`~/scripts/ethernet-watchdog`. The installer resolved only the source name, so
source-layout success hid an installed-layout defect. This matches the known
`local-systemd-installed-prerequisite` and
`local-absolute-installed-cli-contract` failure classes: static source checks
do not prove deployed paths.

## Resolution

Resolve the watchdog from the installer's own directory first
(`ethernet-watchdog`, the deployed target name), and fall back to the repository
source path only when that sibling is absent. The fallback keeps repository
invocation working.

## Verification

- RED: the deployed-layout test failed before the change.
- GREEN: the installer suite then passed all 7 scenarios, including a deployed
  copy resolving its sibling watchdog.
- Live: `/home/kevin/scripts/ethernet-watchdog --status` already reported
  `nic_active=1 icmp=1 dns=1`; the installer status check is repeated after the
  fix.

## Follow-up

The root timer remains uninstalled until the operator runs the sudo installer.
Activation stays pending until a real dropout recovers automatically.
