# Codex plugin update probe fixture

This report tracks the isolated plugin-update probe used to validate the daily updater. Create an isolated Codex home before running the fixture, then verify installation changes without touching live plugins.

## Symptom and impact

The first fixture exited 1 because CODEX_HOME pointed at a directory that had not been created. No live plugin or user configuration changed.

## Evidence and lookup

Codex reported: CODEX_HOME points to a path that does not exist. Searched tracked memory for `CODEX_HOME path does not exist`; no applicable fixture remedy was established before retrying.

## Status and next steps

Resolved: explicitly creating the fixture home made the actual Codex 1.0.0 -> 1.0.1 installation probe pass (exit 0), including changed installed skill content. No live plugins changed. A later ledger inspection used a nonexistent sources key; inspecting the actual top-level keys identified reports as the correct collection. Both were fixture/inspection mistakes, not updater failures.

## Resolution and learning

Create scratch directories before assigning CODEX_HOME; inspect JSON keys before indexing an unfamiliar ledger. No new general guidance: existing optional-path discovery and fixture-contract practices cover these setup mistakes. Installer tests passed 4/4 and nearby timer tests 8/8. Live network updating remains untested.
