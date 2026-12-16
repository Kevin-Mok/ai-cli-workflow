# Firstmate Discord mirror

The local user service mirrors new text between the bound Firstmate Codex thread and private #firstmate. Discord messages from the configured owner wake the bridge immediately and are verified through Discord REST. The bridge uses the installed Codex app-server proxy to start a turn or steer the active turn. A five-second poll covers missed gateway events.

- The service is enabled as `firstmate-discord-bridge.service`. It depends on the machine, the managed Codex daemon, and the bound thread remaining available.
- To check service health, run `systemctl --user status firstmate-discord-bridge.service`. To pause it and prevent autostart, run `systemctl --user disable --now firstmate-discord-bridge.service`. To resume, run `systemctl --user enable --now firstmate-discord-bridge.service`.
- The first launch sets cursors at the current channel and thread history. The local journal preserves cursors and suppresses duplicate sends across service restarts. Ambiguous sends are retained in the journal for manual reconciliation.
- The mirror forwards text from new chat messages. It ignores raw tool output, attachments, and historical messages, and masks common credential formats. The bot receives an outbound update only after that item finishes streaming in Codex.
- Verification so far includes the real Discord-to-active-Codex test, an automatic reply to that message, and service restart with a retained journal. A live Gateway message reached the active Codex turn in 0.97 seconds. A full machine reboot has not been tested.
