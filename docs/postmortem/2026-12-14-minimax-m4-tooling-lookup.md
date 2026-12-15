# MiniMax M4 implementation tooling lookup

Six task-local tooling and implementation failures interrupted the MiniMax benchmark edit. This record preserves their evidence and prevents unrelated ledger repair from being mixed into the model-routing change.

## Symptom

1. An exact-text edit for a cycle-burn format string returned `Could not find oldString` before changing the file.
2. The installed postmortem instructions suggested `search ... --compact`, but the tracked helper rejects that flag. Retrying with the tracked no-flag syntax then stopped on two pre-existing reciprocal-link ledger errors.
3. Registering this report hit a second exact-lookup miss because the supplied indentation did not match the two-space `sources.json` prefix. No ledger bytes changed.
4. The first integration GREEN attempt raised `KeyError: 'windows'` in 17 tests. `_new_plans` copied plan scalars but did not initialize the `windows` mapping before `_fill_plan_windows` wrote it. The MiniMax router exclusion remained intentionally RED.
5. The next attempt left four benchmark failures. A $26.3915 MiniMax replay instead of the $0.80 fixture proved the test was reading the real DB: the new loader resolves `AI_PACE_OPENCODE_DB` at call time, but the test exited its environment patch before calling the loader. Keep the patch active through the workload read; production guardrail math is not implicated by this fixture failure.
6. `fish -n dot_config/fish/config.fish.tmpl` exited 127 on the existing chezmoi `{{ if ... }}` directive at line 124. The source is a template, not directly parseable Fish. Render it with `chezmoi execute-template` before the syntax check; do not alter the directive.
7. `refresh-config --help` under the harness Bash returned `command not found`. This is a Fish command-resolution issue, not a config apply result. Inspect the Fish function/alias and repo script before invoking the real refresh through its supported environment.
8. Exact-target `chezmoi diff` reported `/home/kevin/.config/fish/config.fish: not managed`. The Fish template cannot be deployed through that target path in this setup. Update the live Fish block directly from the reviewed template; keep chezmoi apply scoped to targets it actually manages.
9. The first post-deploy Fish verification returned no matches because its grep assumed one `abbr --show` layout. Inspect the actual `abbr --show`/`abbr --list` output before changing any abbreviation; deployed file hashes and Fish syntax already passed.
10. Live detailed output printed `fallback: Hold oc(...)` when MiniMax was healthy. The renderer used the guardrail's hold advice as a fallback label. Pin a separate always-visible `ocd -> ocf` fallback-order assertion, then render fallback commands independently of hold/trigger advice.
11. Independent review confirmed the top dashboard still emits a red Critical `OpenCode Go burning ... cap` alert from early-cycle burn while MiniMax rolling spend is only $0.02. This violates the informational-only cycle-burn requirement. Add a render-level GLM-spike regression before demoting/relabeling that alert. Review also found legacy threshold-key drift, missing-DB overconfidence, compact fallback-doc ambiguity, and token-mix test gaps.

## Impact

The failed edit made no file change. Postmortem retrieval was unavailable, so no prior remedy was assumed or applied. The unrelated PipeWire ledger errors remain untouched.

## Evidence

- Edit tool: exact lookup failure for `dot_local/bin/ai_pace_benchmark.py`; the file already had the intended format string, so no correction was needed.
- Two `sources.json` edit attempts used indentation inferred from numbered display output. Byte inspection with `repr` proved the actual prefixes are one space for `"reports"`, two for `{`, and three for `"sha256"`. No ledger bytes changed. Stop retrying the same assumed indentation; use the byte-verified text.
- A later `interactive_model` edit repeated the same leading-space mistake twice. The file was unchanged. Byte inspection showed 24 spaces, not the assumed 25. Subsequent targeted edits replace a unique token or use byte-verified indentation instead of guessing from rendered output.
- `python3 .../postmortem_memory.py search --help`: `search` accepts only `query` and optional `--knowledge`.
- Tracked `dot_agents/skills/postmortem-memory/SKILL.md` documents the no-`--compact` syntax; the installed skill copy is stale in this respect.
- Search exit 2: report `86aacb...` lacks reciprocal finding `local-pipewire-stream-server-mute`; that finding lacks reciprocal source `38716a...`.

## Root Cause

The edit misses came from guessed rather than byte-verified context; one target already had the intended text. The benchmark exception came from an uninitialized plan `windows` mapping. The four benchmark failures came from fixture environment scope, not production spend math. Direct Fish parsing incorrectly treated a chezmoi template as rendered Fish. Separately, the installed postmortem `--compact` example is stale and the tracked ledger has unrelated reciprocal-link damage.

## Resolution

- Initialized each plan's `windows` mapping before filling window metrics.
- Kept `AI_PACE_OPENCODE_DB` patched through the test workload read.
- Moved cycle burn out of Critical alerts into an Informational section, aligned the legacy 3.3% threshold, and restored its informational JSON key without re-enabling the trigger.
- Added partial guardrail status when rolling-spend telemetry is unavailable; malformed DB rows are skipped.
- Used byte-verified edit context and rendered Fish with `chezmoi execute-template` before `fish -n`.
- Used the tracked postmortem command syntax. Left the PipeWire ledger errors and installed skill copy unchanged.

## Verification

`python3 -m unittest tests.test_ai_pace_lanes -v` passes 25 tests, including the former plan-window, guardrail, replay, text/vision router, output-width, fallback-label, Critical-cycle-alert, legacy-schema, missing-DB, malformed-row, token-mix, and observed-overnight reproducers. Python compilation, Bash syntax, JSON validation, and rendered Fish syntax pass. The 28 Fish alias/abbreviation regressions also pass. Exact managed targets applied with matching source/live hashes; fresh Fish expands all requested lanes. The live provider probe returned `OK — minimax-m4`.

## Lookup Record

Queries were `edit oldString not found exact text mismatch` with `--compact` and the supported no-flag form. No applicable finding was retrieved because the ledger contract failed first. Applicability of the two returned errors: unrelated to MiniMax; evidence is sufficient only to leave them out of scope.

## Remaining Limits And Learning Decision

Task-local fixes are `verified_fix` at code/test scope. Live deployment and provider activation are verified separately in `plans/switch-oc-minimax-m4.md`. No new generalized finding: existing exact-edit and fixture-isolation practices cover the implementation issues. The unrelated PipeWire ledger errors remain `unresolved` and out of scope. The targeted postmortem check is expected to report those pre-existing errors rather than certify the full ledger.
