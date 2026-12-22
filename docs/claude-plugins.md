# Claude Code plugins

Upstream skill packs that ship a native Claude Code plugin are installed as
plugins instead of symlinked copies, so Claude gets upstream updates daily.

- `scripts/executable_claude-plugins-sync` is the plugin list. It adds missing
  marketplaces, installs missing plugins, then updates all of them.
- `run_onchange_after_install-claude-plugins.sh.tmpl` runs it on `chezmoi apply`
  whenever the list or timer changes, and enables the timer.
- `skills-update.timer` runs `scripts/executable_skills-update` daily at 09:00
  (`Persistent=true`): applies repo skills to `~/.agents/skills` (skipped with a
  warning if a live skill was edited outside the repo), runs the plugin sync,
  then relinks Claude skills. Restart sessions to pick up updates.
- `dot_claude/settings.json` records `enabledPlugins` and
  `extraKnownMarketplaces`, so a fresh machine declares the same set.
- `scripts/executable_link-claude-skills` (run by chezmoi and the timer) links
  `~/.agents/skills/*`, then Codex-only top-level `~/.codex/skills/*`, into
  `~/.claude/skills`, skipping any name a plugin provides or listed in
  `superseded`. Sources are never modified.
- Codex plugins with a Claude build (mattpocock-skills, ponytail,
  modern-web-guidance, caveman) and claude-mem are in the same
  plugin list. OpenAI-bundled Codex plugins and `~/.codex/skills/.system` are
  Codex-only.
- The design-skill cull (`docs/design-skills.md`) holds in Claude too:
  superpowers, ui-ux-pro-max, scroll-world, 21st-* and review-animations are not
  installed or linked, and `~/.codex/skills/upstreams` clones are not pulled.
- `sentry-skills`, `emil` and `higgsfield` are installed but disabled
  (2026-12-22): no recorded use, and together they took about a third of the
  skill listing. Turn one back on with `claude plugin enable <name>@<marketplace>`,
  then restore its rows in the sync script and `dot_claude/settings.json`.
  Codex keeps its own Higgsfield plugin (`docs/design-skills.md`).
- claude-mem 9.x writes placeholder `CLAUDE.md` files into folders it sees;
  `dot_claude/CLAUDE.md` then clashes with `CLAUDE.md.tmpl` and breaks every
  chezmoi run. `CLAUDE_MEM_FOLDER_CLAUDEMD_ENABLED=false` in
  `~/.claude-mem/settings.json` (newer default) and the daily update stop it.

Add a plugin: append its marketplace and `plugin@marketplace` to the sync
script, run `rf`, then copy the updated `~/.claude/settings.json` into the repo.

Repos without a Claude plugin (motion-primitives, paper-shaders, shadcn,
trickle-ui, vercel agent-skills, OpenAI skills) stay symlinked from
`~/.agents/skills`; they are pinned vendored copies and update only through
reviewed repo changes.

## Check

    systemctl --user list-timers skills-update.timer --no-pager
    journalctl --user -u skills-update -n 30 --no-pager -o cat
    claude plugin list
