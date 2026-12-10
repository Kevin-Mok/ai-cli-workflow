# Wi-Fi menu probe triggered Fish startup writes

The shell probe used ordinary Fish to check whether `wifi-menu` was installed.
Fish startup tried to write fnm runtime symlinks, Fish universal variables,
and the generated alias catalog. The sandbox blocked those writes. Ethernet
and Wi-Fi settings were unaffected.

The incident search for `fish startup read-only filesystem fnm slash aliases`
returned general shell startup and sandbox findings. The
[earlier Fish inspection report](2026-10-23-agent-policy-fish-inspection.md) records the
same symptom and the startup-free workaround. The clean `fish --no-config`
probe reported `wifi-menu=missing` and `nmtui-connect=present` without startup
errors. The tracked and generated abbreviation both resolve `wm` to
`sudo wifi-menu`. Existing Fish startup guidance covers the incident.
