# Restrict the i3 Q wallpaper pool

Make Q choose from dim and bright recursively, including editing and non-editing. Keep other wallpaper shortcuts unchanged.

## Scope and decisions
- Change both hostname variants of Q in dot_config/i3/config.tmpl; reuse shuffler image filtering and cache.
- Choose dim or bright equally, then shuffle that directory recursively.
- Live i3 config is newer and migration-preserved (chezmoi reports not managed); preserve its unrelated differences and apply the same narrow replacement.
- Existing dirty files, including README, smoke tests and postmortem ledger, are protected; append only task-specific documentation.

## Checklist
- [x] Inspect bindings, live config and existing tests.
- [x] Observe RED for Q category selection; implement the two binding changes.
- [x] Run focused tests, refresh-config and validate/reload live i3.
- [x] Record verification and remaining limits.

## Verification and rollback
Run tests/test_shuffler_images.py with fixtures containing all four category directories and spaces. Validate live i3 with i3 -C and reload through i3-msg. Manually press Ctrl+Alt+Q (Ctrl+Shift+Q on x1-carbon) and inspect wallpaper history. Roll back only the Q substitutions in source and live config. Desktop visual acceptance remains manual.

## Results and review
- RED: new Q test failed against the old full-root binding (4 other tests passed).
- GREEN: all 5 shuffler tests pass; bash tests/test_apply_pywal_theme.sh exits 0.
- refresh-config completed successfully using no-config fish and explicit helpers.
- Both template Q variants and the desktop live Q binding now select dim/bright. Existing non-Q tests still pass.
- i3-msg reload returned success:true; authorized i3 -C exited 0 and raw get_config confirmed the loaded Q binding. Initial validation emitted existing wheel command deprecations. Physical keypress and wallpaper visual acceptance remain manual.
- git diff --check passed. No commits or pushes requested.
- Docs updated: README shortcut note and existing smoke-test expectation. Unrelated dirty hunks retained.
- Rollback: replace the nested category selection with the Backgrounds root in only Q bindings; live pre-change copy is /tmp/i3-q-config-before.

## Handoff
Atomic change: update Q in template/live config, retain other shortcuts, test all four folders, refresh and reload.
Cursor prompt: Review only the i3 Q wallpaper bindings and tests/test_shuffler_images.py; preserve equal dim/bright selection, recursive editing/non-editing support and the other bindings' full-root behavior.
Suggested commit: fix(i3): restrict Q wallpapers to dim and bright
Manual: reload i3, press Ctrl+Alt+Q repeatedly (Ctrl+Shift+Q on x1-carbon), and inspect wallpaper-history for dim/bright selections; compare W/R behavior.
