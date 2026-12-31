# Brightwick preview lifetime

The temporary preview process exited with status 143. PC, Wi-Fi and Tailscale requests to that port then refused connections during the 3.2.0 handoff. All 100 files on both public sites matched the tag. The release was unaffected.

The lookup for “preview server process terminated after session systemd-run” found unrelated service and console guidance. No stored fix matched. The port had no listener, while the managed Brightwick service remained active. Check the managed service and its served files before sharing local links.

The preview depended on a terminal session. Its termination removed all three temporary endpoints together. The persistent service required no restart. The existing brightwick-url command matched the page and Wasm on PC, Wi-Fi and Tailscale. The version probe reported live v3.2.0 and tag v3.2.0. The crop and release modules also matched on all three networks. Use the managed addresses from the version probe for handoffs.
