# Fish `bg` shortcut request took 4m15s because a full refresh cannot deploy a preserved alias

## Symptom and impact

`@fish-alias bg ~/Backgrounds` should be a sub-30-second shortcut edit. The
tracked template `aliases/key_dirs.tmpl` was edited in a few seconds, then the
delivery step ran a full `refresh-config`. That apply walked the whole managed
tree, hit pre-existing drift in `.agents/skills/gh-fix-ci`
(`DA` directory entries, and a repeated
`has changed since chezmoi last wrote it (overwrite/all-overwrite/skip/quit)?`
prompt ending in `EOF`), and stopped with
`❌ Apply stopped; review local differences privately with chezmoi diff`.
Whole-tree `chezmoi diff`, `chezmoi status`, `chezmoi managed` and `chezmoi data`
inspection added further minutes, and `chezmoi diff` alone exceeded the 120s
command timeout. Total user-visible latency was 4m15s for a one-line shortcut
change, and the alias was still not live when the refresh aborted.

The delivered alias itself was correct: `bg` now expands to `cd ~/Backgrounds`,
while the older `bg ~/Pictures/Backgrounds` line is preserved as a comment, and
`fbg` still uses `~/Pictures/Backgrounds` for ranger.

## Lookup record

Searched tracked postmortem memory before remediation:

- `search "fish alias refresh-config slow chezmoi drift"` returned
  `local-screensaver-launcher-mode-drift` (exact-target reconcile instead of a
  forced broad apply) and `local-fish-optional-scalar-test` (unmanaged local
  Fish config). Neither covered shortcut delivery latency.
- `search "key_dirs render aliases live file sync-shortcuts"` returned
  `local-clean-install-parent-transaction` and an unrelated OpenCode TUI
  finding; no match for the alias deploy path.
- Direct inspection found `local-chezmoi-preserved-target-activation`
  (`operational-drift.md#local-chezmoi-preserved-target-activation`), which
  states that migration-preserved targets keep needing explicit reconciliation.
  That was applicable and superseded the assumption that `refresh-config`
  deploys the alias.
- `fix-search`/`permanent-fixes.json` held no fish-alias or shortcut-deploy
  entry, so no stored fix applied.
- Verified applicability with `chezmoi data`: `migrationPreservedTargets`
  contains `aliases/key_dirs`, `aliases/key_aliases` and `aliases/key_files`
  (417 presets), and `.chezmoiignore` ranges over that list, so
  `chezmoi apply` excludes exactly the files a shortcut edit changes.

## Cause

1. The skill instructed a full `refresh-config` after every shortcut edit.
   `refresh-config` ends with `sync-shortcuts` and `source key_abbr.fish`, but
   only after `chezmoi apply` succeeds, so any unrelated drift anywhere in the
   managed tree blocks shortcut delivery even though shortcuts need no apply.
2. `aliases/key_dirs` is a migration-preserved target excluded from
   `chezmoi apply`, so the successful part of a full refresh would never have
   deployed this edit anyway. The apply work was pure overhead for this request.
3. The agent then explored the drift with whole-tree `chezmoi diff`/`status`/
   `managed` calls instead of the narrow deploy path, adding minutes of read-only
   reconnaissance for a one-line change.
4. The helper's conflict handling was already correct; only the deploy step was
   wrong, and the earlier postmortem knowledge about preserved targets was not
   consulted until after the refresh had failed.

## Remedy

Shortcut-only changes skip `chezmoi apply` entirely:

1. Edit the tracked template (`aliases/<kind>.tmpl`) with the helper.
2. Render it into the preserved live catalog and diff before writing:
   `chezmoi execute-template < aliases/key_dirs.tmpl > /tmp/key_dirs.rendered`,
   then compare with `~/aliases/key_dirs` and expect only this request's lines.
3. Copy the render over `~/aliases/key_dirs` (preserved target, live file owns
   the content), then run `sync-shortcuts` to regenerate
   `~/.config/fish/key_abbr.fish`.
4. Verify with `python3 scripts/executable_check-fish-abbr bg 'cd ~/Backgrounds'`.

`refresh-config` stays for changes that also touch chezmoi-managed targets, and
stops being the shortcut deploy step. This path is now written into
`dot_agents/skills/fish-alias/SKILL.md` (and the preserved live skill copy) and
into `tasks/lessons.md`.

## Verification

- `chezmoi execute-template < aliases/key_dirs.tmpl` versus live
  `~/aliases/key_dirs` differed only in `# bg ~/Pictures/Backgrounds` and the new
  `bg ~/Backgrounds`, so the render was safe to copy.
- `sync-shortcuts` exited 0; `~/.config/fish/key_abbr.fish` line 32 reads
  `abbr bg 'cd ~/Backgrounds'`.
- `scripts/executable_check-fish-abbr bg 'cd ~/Backgrounds'` printed
  `✅ PASS: bg + Space -> cd ~/Backgrounds; never executed`.
- Deploy from render to verified expansion completed in seconds, versus 4m15s
  for the failed full refresh.

## Budget guard

The incident produced an executable latency budget instead of an assumption.
`tests/test_fish_alias_latency.py` builds a disposable HOME and a disposable
git repository carrying this repository's real privacy-gate hooks, runs the
real helper with `--apply`, renders the template into the sandbox catalog, runs
`sync-shortcuts`, then the abbreviation checker, then commits and pushes to a
local bare remote. It fails above 30 seconds and prints per-stage timings.

First run: 12.32s total, with helper 4.29s, deploy 1.36s, checker 0.15s,
privacy-gate commit 1.83s and push 4.68s. A real `git push --dry-run` on this
host also measured 1.4s with the same hooks. The skill now halts delivery at
30 elapsed seconds, forbids full-tree `chezmoi` reconnaissance on a shortcut
request, and points at that test as the budget's proof.

## Gate fix

The first honest end-to-end measurement on this repository, not the sandbox, was
about 100s: roughly 61s in the pre-commit privacy gate plus 38s in pre-push. The
gate re-read and rescanned every blob in the index on every commit, one
`git cat-file` subprocess per file, so its cost tracked repository size rather
than diff size. `git push --dry-run` later measured 1.4s, proving the scan lives
in the commit path.

`scripts/privacy_gate.py` now keeps an exact content-addressed cache at
`.git/privacy-gate-cache.json` (mode 0600). Each entry is keyed by blob OID plus
the path reference and holds that file's reviewed categories; the fingerprint
covers the gate source, the scanner, the approvals file and the private rules
source, so any change to the detection logic invalidates the whole cache. Warm
entries skip both the `cat-file` read and the content scan; path-derived
categories, approvals and identity checks are recomputed every run, and value
disclosure (`--show-values`) bypasses the cache entirely. New or changed blobs
are still scanned in full, which
`tests/test_privacy_gate_cache.py` proves by staging a fresh email leak and
requiring a block.

Measured cold scan 38.3s, warm scan 2.7s on 3630 index entries.

The repair is registered as permanent fix `local-privacy-gate-full-index-rescan`:
`fix-run` refreshes the hook bundle, warms the cache and verifies mode 0600, and
refuses to warm a candidate that still reports findings (verified 2026-12-23:
cold 34.6s, warm 2.1s).
 Existing gate
suites keep passing (95 tests, 2 pre-existing fixture failures that also fail on
the previous commit). The installed hook bundle was refreshed with
`scripts/executable_privacy-gate install` so commits use the fixed code.

## Remaining limits

- `refresh-config` still aborts on the unrelated `.agents/skills/gh-fix-ci`
  drift; that needs a separate decision about the drifted skill directories and
  was deliberately left untouched.
- Aliases remain unmanaged by design; every future shortcut edit still needs the
  explicit render step, which has no automatic guard beyond this guidance.
- No timing harness runs the skill end to end, so the speed claim rests on this
  observed occurrence.
