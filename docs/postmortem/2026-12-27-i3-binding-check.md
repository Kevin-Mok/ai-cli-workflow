# i3 shortcut verification

The reload succeeded, but parsing default i3-msg get_config output raised JSONDecodeError. Only verification was blocked.

Lookup for `i3-msg get_config JSONDecodeError` matched local-i3-startup-workspace-quote-loss. Its raw output guidance applies to this check. Verify the live binding with raw IPC output.

Resolved. Default output began with a config comment. `i3-msg -r -t get_config` returned JSON containing exactly one Super+Backspace binding. No desktop repair was needed.
