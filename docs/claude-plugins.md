# Claude Code plugins

Upstream skill packs that ship a native Claude Code plugin are installed as
plugins instead of symlinked copies, so Claude gets upstream updates daily.

- `scripts/executable_claude-plugins-sync` is the plugin list. It adds missing
  marketplaces, installs missing plugins, then updates all of them.
- `run_onchange_after_install-claude-plugins.sh.tmpl` runs it on `chezmoi apply`
  whenever the list or timer changes, and enables the timer.
- `claude-plugins-sync.timer` runs it daily at 05:15 (`Persistent=true`).
  Restart Claude Code sessions to pick up updates.
- `dot_claude/settings.json` records `enabledPlugins` and
  `extraKnownMarketplaces`, so a fresh machine declares the same set.
- `run_after_install-claude-skills.sh.tmpl` skips linking any `~/.agents/skills`
  entry a plugin already provides (same name, or listed in `superseded`).
  Codex keeps using `~/.agents/skills` unchanged.

Add a plugin: append its marketplace and `plugin@marketplace` to the sync
script, run `rf`, then copy the updated `~/.claude/settings.json` into the repo.

Repos without a Claude plugin (motion-primitives, paper-shaders, shadcn,
trickle-ui, vercel agent-skills, 21st, OpenAI skills) stay symlinked.

## Check

    systemctl --user list-timers claude-plugins-sync.timer --no-pager
    journalctl --user -u claude-plugins-sync -n 20 --no-pager
    claude plugin list
