# Scoped refresh stopped after applying two scripts

The i3 bar deployment ran `refresh-config` in Fish with `--no-config` so
startup code would stay outside the update. Fish reported `cli-message:
command not found`, and the refresh returned 127 after applying the two
managed scripts. The left bar config and i3 reload had yet to run. Both
installed scripts matched their approved staged copies byte for byte.

The incident lookup for `refresh-config cli-message command not found`
returned general path discovery and unrelated i3blocks config findings.
The repo defines `cli-message` in `dot_config/fish/functions/cli-message.fish`.
The scoped retry sourced that dependency explicitly after checking the
installed files. The helper then exited 0 and i3 accepted the reload.
This is existing dependency discovery and partial-state handling, with no
new general rule. Restarting an unchanged i3 status command is a separate
activation step after updating its files.

The reload left the existing wrapper PIDs running. An in-place restart
picked up the wrapper. The first restart dropped an empty workspace on the
secondary output. The final restart preserved the then-existing workspace
placement and focus. The final bar-only capture showed full labels with
three workspaces.

Two diagnostic commands also needed corrections. A status frame had an
unnamed entry, so the width probe filters named blocks. The first isolated
i3 fixture lacked the v4 config header, so i3 treated it as a legacy config
and the screenshot showed the default status generator. With an explicit v4
header, the isolated i3bar check passed full, crowded, and restored layouts.
