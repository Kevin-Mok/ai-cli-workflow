# Local operational knowledge

- 2026-10-15: Quota uses `/home/kevin/.local/bin/quota-axi`, which launches quota-axi 0.1.63 under the already installed Node 23.6.0 runtime.
  The shell's Node 22.15.0 is below the quota release's declared Node >=22.19 requirement.
  Update the launcher if Node 23.6.0 is removed; verify with `quota-axi --version` and the detect-only bootstrap check.
- 2026-10-15: AXI hook setup reported installed integrations; a new agent session is required to load ambient context.
  The required global config refresh stopped at a protected `.claude/settings.json` local difference; preserve it pending review.

- 2026-10-15 follow-up: Initialized fish prepends fnm paths, so verification from the supervisor's inherited PATH did not prove the user's startup path.
  Removed quota-axi 0.1.8 from the old Node 22.15 global prefix; fresh fish -c and -ic now resolve the compatible Node 23.6 package and pass startup.
  Future quota upgrades need a compatible runtime; an unversioned reinstall under the old runtime can recreate the shadow package.
  Fish initialization currently changes into linux-config; reproduction commands must change into firstmate after initialization when matching a firstmate-terminal action.

- 2026-11-10: The no-mistakes daemon PATH includes ~/.local/bin but excludes fnm installation bins. Caller doctor resolving Codex does not prove daemon visibility. A missing ~/.local/bin/codex link to /home/kevin/.local/share/fnm/node-versions/v22.15.0/installation/bin/codex was added; bare codex --version under the unchanged actual daemon PATH then returned codex-cli0.167.0. Update this link if that fnm prefix is removed. Keep the private validator default explicitly codex; do not use auto or request Claude login. Global config is read afresh for each new run in v1.84.0, so neither repair required restarting the shared daemon.

- 2026-11-10: The validation daemon also lacked pnpm and used system Node18. Its new ~/.local/bin/pnpm launcher delegates to existing ~/.local/share/pnpm/pnpm and scopes child PATH to the installed fnm Node22.15.0. Under actual daemon PATH, pnpm9.15.4 and pnpm exec node v22.15.0 were verified without global Node/service changes. Use pnpm exec node for direct validation CLI checks; pipeline agents must install their own locked dependencies. Update the launcher if that Node prefix is removed.

- 2026-11-11: This Codex session's protected watcher command must be invoked directly as `bin/fm-watch-checkpoint.sh --seconds 180`; an env/bash wrapper is rejected before execution. The direct entry point returned a real worker notification. An already-running refusal preserves the singleton; inspect that existing cycle rather than creating or killing another watcher. Bounded watcher PIDs can exit between inspection and reuse.
