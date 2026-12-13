# Night skill refresh preflight failure

This records the refresh blocker and the scoped activation used for the night and
morning skill updates, while preserving unrelated configuration ownership.

## Symptom and impact

A read-only inspection using normal `fish -c` startup attempted writes outside
the sandbox (fnm multishells, universal variables and aliases). The no-config
Fish refresh command then exited 1; its log `/tmp/refresh-config.puAzEkm1.log`
shows the same ChezMoi inconsistent-state error: `.config/mimeapps.list` is
mapped by both `dot_config/mimeapps.list` and
`dot_config/private_mimeapps.list`. An exact-target ChezMoi dry-run hit the same
source collision. The public mimeapps file was already untracked at turn start;
neither source was changed.

## Status and next steps

Resolved for skill activation; full refresh remains blocked. After the preflight
confirmed installed skill files matched HEAD, approved guarded activation copied
only `night/SKILL.md` and `morning/SKILL.md` from the tracked source. The helper
exited 0 and byte verification passed. It refused symlinks or source/installed
mismatches. No unrelated files changed. Keep both MIME sources untouched; the
duplicate mapping requires separate ownership reconciliation before a full
refresh can pass.

## Lookup and learning

Searched `chezmoi status duplicate target mimeapps private_mimeapps refresh-config`
and `refresh-config MIME conflict duplicate target status exit 1`. Existing
`local-mime-drift-reconcile` and `local-refresh-snapshot-ownership` guidance
applies to conflict handling and preserving unrelated ownership. The matching
2026-10-30 local-drift report records an identical fatal duplicate; the
2026-10-30 mpv report preserves the same MIME conflict as unrelated. No new
reusable finding: this incident repeats those boundaries. Full refresh is
unresolved; scoped skill activation is a verified workaround, not a refresh fix.
