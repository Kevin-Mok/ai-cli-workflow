# Lavish editor ownership

- The orchestrator owns every poll, as a tracked background job
  (`lavish-axi poll <file> --owner orch --takeover`). Re-run it when it
  returns; `--takeover` reclaims the session if the fallback picked it up.
- Subagents hand the artifact path back. They never poll or own an editor.
- Before ending a turn with an open editor, start the fallback in tmux. It
  stands by while orch listens, then forwards to orch, or to eco if orch is
  unreachable:

  ```bash
  node ~/coding/b-christmas-card-26/scripts/lavish-relay.mjs --file <absolute html> --forward <orch session id> --owner eco-fallback
  ```

## Artifact theme

Every artifact Kevin did not ask to look different uses the GitHub dark palette
through the `dark-theme` skill (`dot_agents/skills/dark-theme/SKILL.md`): `#0d1117`
canvas, `#161b22` panels, `#30363d` borders, `#f0f6fc` text. Never leave Lavish's
default `data-theme="luxury"` in place. An explicit light or brand request wins.
