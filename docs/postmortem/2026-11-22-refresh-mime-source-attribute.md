# Refresh imported MIME associations without the private attribute

The November 22 `refresh-config` run installed the USB recovery script and reported `REFRESH COMPLETE`. Its local import also changed the source filename for the MIME associations from `dot_config/private_mimeapps.list` to `dot_config/mimeapps.list`.

Before refresh, chezmoi reported `MM .config/mimeapps.list`. The live file was mode `0664`. Refresh backed up the prior source and ran `chezmoi re-add`; the resulting ordinary source matches the live file byte for byte. The refresh helper's duplicate handling preserves the private source when both names exist, but this import replaced the private name. Postmortem memory lookup for `refresh-config local drift reconcile mimeapps conflict` matched `local-mime-drift-reconcile`. That finding covers MIME content reconciliation, while this incident concerns the source attribute after import.

The imported bytes matched the tracked content. Moving the source back to `private_mimeapps.list` restored its private attribute without changing the MIME associations. A target-scoped chezmoi apply set the live mode to `0600`. A second `refresh-config` completed without importing MIME again. The helper can still encounter this condition if the live permissions drift. The pre-import backup is available for rollback.

The first memory ledger insertion stopped before writing because a substring matched both top-level and nested `findings` keys. The corrected edit anchors keys to the start of a line and validates the JSON before writing.
