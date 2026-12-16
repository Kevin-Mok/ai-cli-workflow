# Postmortem: Firstmate OpenCode plugins fail to load on OpenCode v2.5.1

- Date: 2026-12-12
- Status: verified_fix (all five ported plugins verified loading "active" against
  the live opencode v2.5.1 server in a scratch location, then installed in the
  real checkout by fix.sh; /api/plugin reports every fm-primary-* "active" at
  /home/kevin/coding/firstmate with no fresh load failures in the server log)
- Root-cause confidence: confirmed

## Symptom

OpenCode Plugins panel shows all five
`~/coding/firstmate/.opencode/plugins/fm-primary-*.js` entries as
"failed, local":

- fm-primary-cd-check.js
- fm-primary-pretool-check.js
- fm-primary-sessionstart-nudge.js
- fm-primary-turnend-guard.js
- fm-primary-watch-arm.js

Server log (`~/.local/share/opencode/log/opencode.log`) for each:

```
failed to load plugin target=.../fm-primary-*.js
cause="... Plugin must export a default definition with an id and an effect or
setup function. (cause: SchemaError(Missing key at [\"default\"]))"
```

## Impact

All five Firstmate OpenCode guardrails were inactive in every session:

- session-start nudge never ran (digest had to be invoked manually);
- watcher/supervision continuity never armed (watcher down ~45h / 163,500s);
- turn-end guard, watcher-arm seatbelt, and cd guard all inert.

No data loss; the guards simply come back after the fix.

## Cause

The plugins are written for the OpenCode V1 plugin API: a named function
export (`export const FmPrimaryX = async ({ client, directory, worktree }) =>
({ "tool.execute.before": ..., event: ... })`). OpenCode v2.5.1 (V2) requires
`export default { id, setup(ctx) }` (or `Plugin.define(...)`) with hooks
registered through the context (`ctx.tool.hook("execute.before", ...)`,
`ctx.event.subscribe(...)`, `ctx.session.prompt(...)`). V2 refuses V1
plugins at load; per the official migration guide, "V1 plugin
implementations do not run in V2."

## Remedy

Ported all five plugins to the V2 shape, preserving behavior:

- pretool/cd seatbelts: `ctx.tool.hook("execute.before", event => ...)` and
  throwing to block (documented V2 mechanism); bash command read from
  `event.input.command` with fallbacks for wrapped shapes.
- sessionstart-nudge: `ctx.event.subscribe({ types: ["session.created"] })`,
  session id from `event.data.sessionID` (defensive fallbacks kept), prompt
  via `ctx.session.prompt({ sessionID, text })`.
- turnend-guard + watch-arm: `ctx.event.subscribe({ types: ["session.idle"] })`;
  the `globalThis["__firstmateOpenCodeWatchArm"]` coordinator handoff between
  the two plugins is preserved unchanged; arm child process handling,
  readiness budgets, retry ladder, and supervision-host mode are
  line-for-line the V1 logic.
- Root resolution now uses `ctx.location.directory` + `git rev-parse
  --show-toplevel` (V2 has no `worktree` argument); identical result in the
  primary checkout, secondmate homes, and crewmate/scout worktrees.

Ported files staged at
`~/coding/firstmate/data/fixes/opencode-v2-plugins/plugins/` and installed by
`fix.sh` (one command), which backs up the V1 files first.

## Verification

- Structural: each staged file default-exports `{ id, setup }` (node import
  check).
- Live load (scratch): copies placed in a scratch location
  (`/tmp/opencode/fm-v2-plugin-verify/.opencode/plugins/`) were loaded by the
  running opencode v2.5.1 server: log shows five `loading plugin` entries with
  zero `failed to load` lines, and `GET /api/plugin` reports all five
  `fm-primary-*` as `status: "active"` (source: local).
- Live activation (real checkout): `fix.sh` installed the five ports with a V1
  backup; `GET /api/plugin` at `/home/kevin/coding/firstmate` reports every
  `fm-primary-*` `status: "active"`, and the server log shows no new load
  failures after install. Remaining manual confirmation: the TUI Plugins panel
  shows no failures, and the next session created in `~/coding/firstmate`
  receives the session-start nudge and arms the watcher on idle.

## Limitations / follow-ups

- The fix is a local (uncommitted) edit to the firstmate repo's tracked
  `.opencode/plugins/`; landing it upstream needs the captain's one-task
  consent through the normal review pipeline. V1 originals are backed up at
  `data/fixes/opencode-v2-plugins/backup-*/` for rollback.
- Any other firstmate home running OpenCode v2 has the same broken guards
  until the port lands upstream.
- `event.tool === "bash"` and `event.input.command` were taken from the V2
  docs' examples; if OpenCode renames the bash tool id, the seatbelts go
  inert again (fail-open) — re-check on major OpenCode upgrades.
