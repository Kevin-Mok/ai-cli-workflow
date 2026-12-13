# ChatGPT updater verification and Fish startup

The updater help command returned successfully, but configured Fish startup
tried to regenerate local state in home and runtime directories that the
sandbox mounts read-only.

## Impact and Evidence

The Fish invocation exited 0 and displayed updater help. Before and after
that output, startup printed denied writes for fnm multishell symlinks,
Fish universal variables, and the live shortcut catalog. These writes were
outside the updater. The installed ChatGPT package was not changed.

## Cause, Resolution, and Verification

Configured Fish loads write-producing startup hooks even for noninteractive
inspection. Lookup with `fish sandbox read-only fnm universal variables
key_aliases` surfaced the reviewed `ext-sandbox-loopback` guidance. Its
permission-boundary principle applies here, but the failing writes were startup
hooks rather than loopback setup. The wallpaper shell inspection report
records the same startup symptoms and an independent workaround.

The updater contract and installer regression tests passed independently.
The repo and installed updater both displayed help without errors using
`fish --no-config`. Exact-target chezmoi apply exited 0 and the installed
updater matched its source byte for byte. The configured Fish startup and live
package upgrade were outside this verification.

Use startup-free Fish for read-only probes in the sandbox. Existing scoped
sandbox and shell startup guidance covers this incident.
