# Temporary Ethernet and Wi-Fi toggle

Use an interactive Wi-Fi picker while Ethernet is connected, then move the default route to Wi-Fi. Restore the existing Ethernet profile on demand or let NetworkManager restore its normal priority at reboot.

## Context and decisions

- The current NetworkManager 1.46.0 machine uses `enp42s0` with the autoconnecting `netplan-enp42s0` profile and `wlp41s0` for Wi-Fi. Observed IPv4 metrics were 100 for Ethernet and 600 for Wi-Fi.
- The existing `wm` abbreviation invokes `sudo wifi-menu`. The executable is missing from the usual system paths. `nmtui-connect` is installed and will provide the picker for the new command.
- The script acts on this PC's named interfaces. The picker may save a newly joined Wi-Fi network and its credentials as NetworkManager normally does. Wired suppression is runtime-only and route priorities and boot configuration are left alone.
- The starting checkout already contained unrelated edits, including README and smoke tests. Preserve those hunks and limit activation to this command.

## Implementation and verification

- [x] Snapshot Git status and inspect the active profile, metrics, existing abbreviation, and NetworkManager command semantics.
- [x] Add CLI tests with fake NetworkManager, Wi-Fi selector, and routing commands. Observe RED before writing the helper.
- [x] Implement `scripts/executable_wifi-menu`. Support `status`, default interactive Wi-Fi mode, and `ethernet` restore. Keep Ethernet up during Wi-Fi selection and until the selected connection and route are confirmed. Attempt Ethernet recovery if the route fails after cutover.
- [x] Add install, restore, and reboot-check instructions in the README and shared smoke tests.
- [x] Run `python3 -m unittest discover -s tests -p test_wifi_menu.py -v`, `bash -n scripts/executable_wifi-menu`, `shellcheck scripts/executable_wifi-menu`, and a live read-only `status`. Record activation and verification results.

### Verification evidence

- RED initially failed all six tests on the absent script. The additional restore assertions independently failed before hotspot disconnect and IPv4 fallback protection were added.
- GREEN passed all seven focused tests. Bash syntax, ShellCheck, and `git diff --check` exited zero. Independent review found the partial IPv6 restore case covered by the final regression.
- Scoped `refresh-config` applied only `~/scripts/wifi-menu` and checked the existing generated `wm` mapping. The installed copy matched its source byte for byte. Its live read-only status reported IPv4 via `enp42s0` and no IPv6 route.
- The operator installed `/usr/local/bin/wifi-menu`. It matched the repository
  source on the follow-up check. A fresh scan and a newly opened native picker
  both displayed `Pixel 9`. After the operator switched, the live default
  route used the hotspot, HTTPS returned 200, and Chrome rendered the
  affected page. Reboot verification still requires a local test. See the
  [picker incident](../docs/postmortem/2026-12-10-pixel-hotspot-picker-visibility.md).

For the manual check, start with both the Ethernet cable attached and a known Wi-Fi network available. Confirm the wired default using `wifi-menu status`. Run `sudo wifi-menu`, select the Wi-Fi network, quit the picker, and confirm the switch. Expect a Wi-Fi default route. Run `sudo wifi-menu ethernet` and expect a wired default again. A separate reboot check starts in Wi-Fi mode with the cable connected, then verifies the wired default returns after a normal reboot.

## Risks and rollback

Run connection changes at the local console so an SSH session cannot be cut off. If Ethernet has no carrier at restore time, keep Wi-Fi active and re-enable Ethernet autoconnect for the next cable connection. When a manual restore succeeds, disconnect the Wi-Fi connection that had been carrying traffic. If Wi-Fi supplies IPv4 and Ethernet restores only IPv6, preserve Wi-Fi and report the incomplete restore. The normal boot preference comes from the existing profile and route metrics, so verify it on the real machine before relying on reboot as a recovery test.

## Review notes

Only the NetworkManager picker may create a persistent network profile. The toggle changes runtime device state and reactivates the named saved Ethernet profile. The refresh was scoped because a full run could apply unrelated home and repository changes.

## Commit milestone

`feat(network): add temporary Wi-Fi switch` includes the helper, tests, and
the related documentation and incident records. The scope helper could not
identify writes, so review used the observed session edits and the saved
dirty baseline. Seven focused tests, Bash syntax, and ShellCheck passed
during delivery. The route probes use reserved documentation addresses after
the first [privacy-gate check](../docs/postmortem/2026-12-10-wifi-menu-route-probe-privacy.md).
Local and upstream history have diverged. Apply only this change to the
current upstream tip for publication. Live reboot verification and the
separate persistent Ethernet preference request remain pending.
