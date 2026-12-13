# FN target shell startup

The target-level update encountered restricted shell startup while inspecting live functions. Use a clean Fish process for focused commands.

- Symptom: `fish -c` emitted read-only filesystem errors for fnm multishells, universal variables and generated aliases; inspection exited 1.
- Impact: inspection failed; no target-level data was lost.
- Lookup: searched postmortem memory for `fish read-only fnm_multishells`. Existing shell-startup/environment guidance applies: unrestricted startup can write outside the workspace.
- Root cause: interactive configuration startup attempts writes outside permitted roots.
- Status: resolved with scoped activation; full refresh remains blocked by unrelated duplicate sources.
- Next steps: use `fish --no-config` with explicit function path for refresh and verification.
- Learning: no new learning; existing execution-environment guidance covers restricted startup. Runtime activation remains separately verified.

- Refresh outcome: refresh-config exited 1 because dot_config/mimeapps.list and dot_config/private_mimeapps.list map to the same target. This pre-existing conflict blocks full refresh; use a scoped helper copy and verify live output. No duplicate source was removed.

- Verification: scoped copy exited 0; live clean-Fish runs at levels 40 and 80 and with --plain report target 80. Regression and Fish syntax checks passed.
