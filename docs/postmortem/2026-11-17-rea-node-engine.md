# REA setup stopped at the Node engine check

REA 6.9.0 stopped before setup on Ubuntu because the invoking shell selected Node 22.15.0. Setup can be retried using a supported Node release through fnm.

## Evidence and status

- The original `npx rea-agents@latest setup` exited 1 and reported a minimum of Node 22.23.4 on the 22.x line. The `prebuild-install` deprecation warning appeared before the fatal engine check.
- `fnm list` showed no installed version in REA's accepted range. The local npm semver implementation rejected 22.15.0 and accepted 22.23.5 for the reported range.
- The postmortem-memory query `Node EBADENGINE fnm unsupported engine` surfaced `local-exact-launcher-runtime-version`. Its exact-runtime verification principle applies. Its GUI shortcut changes do not apply to this invocation.
- Installed Node 22.23.5 alongside the existing releases. `fnm exec --using=22.23.5 -- node --version` returned `v22.23.5`.
- REA's cached 6.9.0 entry point reached `setup --dry-run` with exit 0. A separate offline `npx` check failed because the registry response for the pinned package was absent from the offline cache. With network access, `fnm exec --using=22.23.5 -- npx rea-agents@latest setup --dry-run --filter-output status` returned `planned` and exited 0 from `~/Videos`.
- The engine blocker is resolved. Interactive setup and client registration are pending the user's selections.
