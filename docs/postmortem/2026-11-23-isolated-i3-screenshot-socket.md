# Isolated screenshot check inherited the live i3 socket

A disposable Xvfb check of the Print Screen fallback initially exited 1.
The check reported the desktop i3 mode, then produced no screenshot in
its temporary home. The isolated i3 log showed that its IPC socket was
already in use. The existing desktop socket and clipboard were unaffected.

Postmortem lookup for “isolated Xvfb i3 IPC Socket is already in use I3SOCK”
returned desktop i3 IPC and screenshot diagnostics. Their verification
patterns apply, while the failure here occurs during fixture startup.
Clear the inherited socket setting, configure a private socket explicitly
and direct the readiness probe to that socket before injecting input.

The corrected test configured a socket under its temporary directory and
queried it with `i3-msg -s` after clearing `I3SOCK`. An injected Print key
and drag produced a valid 131 × 131 PNG in the temporary home's
`Screenshots` directory while its `Pictures` symlink pointed to the
read-only USB mount. The isolated X clipboard contained identical PNG bytes
and the command exited 0. This verifies the installed helper and fixture
binding without exercising a physical key or the live desktop clipboard.
