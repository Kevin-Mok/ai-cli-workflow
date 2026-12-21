# Private persona runtime loader

## Purpose

Load all Jarvis chat personas and `leo` assets directly from the private
`~/coding/jarvis-personalities` checkout (`JARVIS_PERSONALITIES_DIR` overrides)
so the public linux-config repository carries no persona content.

## Scope

- `bridge.ts`: resolve `jarvis`, `me`, and `leo` persona paths from
  `personas/<name>.md` and `leo` assets from `assets/leo/`, falling back to
  `~/.config/jarvis/personality-<name>.md`, `~/.config/jarvis/leo/`, and
  explicit per-file env overrides.
- `kevin-dialogue`: same default `me` resolution and fallback precedence.
- Remove the public compiled prompt, chezmoi template, and persona metaprompt
  report; scrub persona lore/content from docs, contract, and plans.
- Drop `JARVIS_PERSONA_FILE` from `jarvis-bridge.service`; live config symlinks
  and fallback paths continue working.
- Update tests for private-dir resolution, fallback, and overrides.

## Checklist

- [x] Add path-resolution tests and kevin-dialogue default-checkout test.
- [x] Implement private-dir resolution in `bridge.ts` and `kevin-dialogue`.
- [x] Remove public prompt/template/metaprompt report; scrub docs/plans/contract.
- [x] Run Bun and Python tests; apply scoped chezmoi/live cleanup; restart and
  check Jarvis; commit/push intended files only.

## Verification

- `cd dot_local/share/jarvis && bun test`
- `python3 -m unittest tests/test_kevin_dialogue.py`
- `jarvis restart && jarvis doctor --plain`
- `git status --short` and scoped diff before commit.
