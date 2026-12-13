# Postmortem search rejected an unsupported option

During 4K status bar verification, the read-only incident lookup exited 2
with `unrecognized arguments: --limit 3`. The option did not exist for the
local search command. The failed lookup did not write project or desktop
state.

The second lookup used `search` with only its query and returned the i3bar
startup-recovery evidence. A separate search for the argument error found
no matching helper contract. The CLI already reports supported arguments.
For unfamiliar commands, inspect the subcommand's help before adding
output controls, and filter a successful read at the caller when needed.
