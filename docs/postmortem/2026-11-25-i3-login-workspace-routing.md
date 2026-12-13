# i3 login workspace routing incident

Chrome and Vesktop could open on a nearly blank workspace button at login. This report documents the startup quoting bug, the fix, and the remaining login check.

## Cause and impact

The startup commands wrapped i3 workspace names in shell single quotes. Those names already contain single-quoted Pango attribute values. The shell removed the attribute quotes before i3 received the name, allowing another workspace with the same number and a broken bar label. The separate focus-switching launch commands also raced each other. A fresh isolated i3 session reproduced the quote loss and Chrome landed in an incorrectly named workspace 6.

The postmortem-memory lookup `i3 reboot blank workspace window routing` found the previous workspace label activation incident. Its exact-name IPC check was applicable, while its live rename workaround addressed a different cause.

## Fix and validation

Native i3 assignments route supported browsers to 3 and Discord/Vesktop to 6; the direct login command selects workspace 1 for unassigned windows. The isolated regression passed with browser, Discord, fallback, manual workspace, and Speechnotes exclusion fixtures.

During validation, the sandbox denied live i3 IPC and Fish's run-directory writes. Full rendered-template `i3 -C` under the default sandbox exited 139 after reporting a read-only runtime log directory and a deprecated wheel binding. The exact contribution of those diagnostics to the crash is unknown. Use scoped live session permissions for deployed validation. The broad refresh preflight also showed `MM .config/mimeapps.list` and this host's ignored i3 config, so apply the i3 hunks directly to avoid importing unrelated state.

## Status and next steps

Isolated routing and live configuration activation are verified. A physical reboot remains to be checked on the next normal login.

The installed candidate passed i3 validation with pre-existing wheel-binding deprecation diagnostics. The reload IPC reply succeeded. The subsequent proof command failed to decode `get_config` because the activation helper omitted i3-msg's `-r` flag. The local backup is `/tmp/i3-login-activation.rnN7G84y/config.before`. Recheck with raw IPC, without a second reload.

Raw IPC with `-r` confirmed the running config equals the installed bytes. The live workspace checker found canonical labels and the tree showed Chrome on 3, Vesktop on 6, and the existing Speechnotes window in the scratchpad. No second reload was needed. A writable temporary `XDG_RUNTIME_DIR` also let full rendered-template validation exit 0 with the existing wheel deprecation diagnostics.
