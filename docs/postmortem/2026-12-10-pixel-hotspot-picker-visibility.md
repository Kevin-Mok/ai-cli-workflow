# Pixel hotspot did not appear in an open Wi-Fi picker

The operator reported that `sudo wifi-menu` did not show the Pixel 9 hotspot.
That prevented selecting the hotspot. The live wired route still used
`enp42s0` during diagnosis.

## Evidence and status

- A search for `Pixel Android hotspot Wi-Fi SSID nmtui NetworkManager missing
  hotspot` found no applicable incident.
- The system command matched the repository source. NetworkManager had Wi-Fi
  enabled and the cached scan already contained `Pixel 9`. A fresh scan saw
  that SSID at 2462 and 5765 MHz.
- A newly opened `nmtui-connect` session in an isolated terminal rendered
  `Pixel 9`. The original window's contents and timing were unavailable, so
  the initial cause remains unconfirmed.

The operator can refresh the scan and reopen the picker. The smoke test now
documents that step. That check did not change the PC's connection.

## HTTPS follow-up

After the operator connected to the hotspot, the wired interface was
disconnected and both IPv4 addresses for the affected site routed through
`wlp41s0`. The site returned HTTPS 200 with a valid certificate. A fresh
Chrome profile displayed the page, and the operator confirmed it loaded.
The cause of the earlier Chrome failure was not established.
