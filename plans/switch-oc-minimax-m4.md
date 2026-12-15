# Switch `oc` to MiniMax M4 Implementation Plan

Switch the interactive OpenCode daily driver to `opencode-go/minimax-m4` with low reasoning, correct its Go/Go Plus pacing benchmark, and keep automated Firstmate workers off the MiniMax/Kimi daytime pool.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make MiniMax M4 (`low`) the verified interactive default while `ai-pace` reports accurate per-model spend, replay economics, fallback advice, and 5h headroom.

**Architecture:** Keep chezmoi sources authoritative and apply them with `refresh-config`. Extract the existing Kimi-only benchmark from the already oversized `ai-pace` script into `ai_pace_benchmark.py`; retain `--kimi-bench` as a compatibility alias while adding `--model-bench`. Keep the existing `.kimi_bench` JSON key and Kimi fields for consumers, adding MiniMax fields rather than renaming the established payload.

**Tech Stack:** Python 3 standard library (`sqlite3`, `unittest`), Bash, Fish, JSON/chezmoi.

**Spec:** The user's 2026-12-14 MiniMax M4 task in this session; prior Kimi-only context is `prompts/kimi-daily-driver-ai-pace-setup-context.md`.

## Purpose And Observable Outcome

- `oc` launches the configured default `opencode-go/minimax-m4`; provider options pin `reasoningEffort: low`.
- Fish exposes exactly the requested `oc`, `ocd`, `ocf`, `ock`, `ocp`, `ocz`, and `pace` lanes; old `ocm` is removed because MiniMax is now `oc`. The generated `aliases/key_aliases.tmpl` override also keeps `ocz --variant low` after `sync-shortcuts`.
- `fm-model-router` rejects both MiniMax M4 and Kimi K3.1 Pro from Firstmate text picks and otherwise preserves DeepSeek/Z.ai routing.
- `ai-pace` benchmarks MiniMax as primary beside Kimi, uses direct monthly-cap/replay-cost ratios, computes rolling-24h per-model rate-adjusted spend, models a 30%/70% hybrid when overnight observations are zero, and displays remaining 5h requests plus 15/25/50-turn capacity.
- MiniMax pools stay scoped to the benchmark. The generic OpenCode Go quota lane keeps its pre-existing `$12/$30/$60` semantics; live review showed that changing it would mislabel account-wide cycle burn as MiniMax spend. `--apply` and harness adapters preserve MiniMax `low` instead of silently restoring Kimi.

## Current Context And Protected Dirty State

Initial `git status --short` on `main` showed pre-existing edits in all five target sources (`dot_config/opencode/opencode.json`, `dot_config/fish/config.fish.tmpl`, `dot_local/bin/executable_ai-pace`, `dot_local/bin/executable_fm-model-router`, `tests/test_ai_pace_lanes.py`) plus unrelated tracked and untracked work. Source and live OpenCode, `ai-pace`, and router hashes matched before this task. Baseline `python3 -m unittest tests.test_ai_pace_lanes -v` passed 7 tests.

Preserve all pre-existing hunks and unrelated paths. Take pre-edit snapshots under `/tmp/opencode/minimax-m4-before/`; rollback only task hunks, never whole-file checkout. No worktree. No unrelated cleanup. The existing `ocm` abbreviation is intentionally replaced by the requested MiniMax-default `oc`/`ock` layout.

## Assumptions And Decisions

- Rolling-24h “dollar spend” means rate-adjusted USD equivalent from recorded token counts; raw DB `cost` remains visible separately because flat-rate plan rows may record zero.
- MiniMax session costs are estimates scaled from the established Kimi 15/25/50-turn costs by the observed $25.09/$86.81 replay ratio: about $0.08/$0.15/$0.39. They are display estimates, not provider guarantees.
- The zero-overnight hybrid cost is `0.30 * all_tokens_at_MiniMax_rates + 0.70 * all_tokens_at_DeepSeek_Flash_rates` over the same observed 3d workload.
- Cycle-to-date monthly burn stays informational. Guardrails use 5h remaining and actual rolling-24h spend for the named model only.
- Go and Go Plus are benchmark alternatives from one quota reading; each has its own daily threshold. A spend between the two thresholds triggers only the Go reason.
- Do not commit or push unless delivery authorization and the unrelated untracked-path owner gate are satisfied. The user requested applied changes and verification, not a commit.

## Ordered Implementation Checklist

- [x] Record initial state, baseline tests, local/source drift, relevant instructions, and protected work.
- [x] Snapshot target files and write behavior tests for the MiniMax default, corrected replay math, per-model rolling spend, plan-aware guardrails, modeled hybrid, 5h headroom, and router exclusions.
- [x] Run `python3 -m unittest tests.test_ai_pace_lanes -v`; confirm RED for the missing MiniMax behavior and record failures.
- [x] Extract/generalize the benchmark in `dot_local/bin/ai_pace_benchmark.py`; minimally integrate `dot_local/bin/executable_ai-pace` and preserve existing lane behavior plus the compatibility flag/JSON key.
- [x] Update OpenCode JSON, Fish abbreviations, and Firstmate router exclusions without disturbing unrelated hunks.
- [x] Run focused tests to GREEN, then broader relevant Python tests and syntax/runtime checks.
- [x] Update `docs/smoke-tests.md` with stable OpenCode/MiniMax pacing and router checks; reconcile this plan and final diff.
- [x] Apply exact reviewed chezmoi targets, sync Fish shortcuts, verify deployed files/abbreviations, and execute the four requested verification commands with complete outputs. Full `refresh-config` was unsafe: it would re-add older live files over newer sources and could touch protected dirty config.
- [ ] Record evidence, residual risks, diff statistics, and rollback notes; report actual commit/push status without implying either occurred.

## RED / GREEN / Regression Checks

- RED: new tests must fail because MiniMax is not the default, replay still multiplies by 10, guardrails still use cycle burn, hybrid collapses without overnight rows, headroom is absent, and MiniMax is not filtered by the router.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes -v` passes all existing and new tests.
- Regression: run the broader test suite or closest relevant test selection, `python3 -m py_compile` on the benchmark/script, `bash -n` on the router, and `fish -n` on source/live Fish config.
- Deployment: exact `chezmoi apply --force --no-tty` targets are permitted only after reviewing source/live drift and saving snapshots. Full `refresh-config` must not overwrite newer sources or protected dirty config. Run `sync-shortcuts` for the generated Fish override.

## Manual Verification

1. `jq . ~/.config/opencode/opencode.json` — MiniMax default and low reasoning; all retained small/agent/Z.ai settings present.
2. `ai-pace` and `ai-pace --model-bench` — MiniMax primary beside Kimi; direct Replay/mo ratios, rolling-24h model spend, plan-aware fallback, hybrid mode, and 5h steps visible. Also run legacy `ai-pace --kimi-bench` as the compatibility check.
3. `opencode run -m opencode-go/minimax-m4 "Reply with OK and your model ID."` — explicit user-authorized paid live probe returns OK and MiniMax model ID.
4. `python3 -m unittest tests.test_ai_pace_lanes -v` — all focused regressions pass.
5. Router fixtures return DeepSeek for protected text picks and free Nemotron vision for protected vision picks; normal DeepSeek and eligible Z.ai picks remain unchanged.

## Risks, Edge Cases, And Rollback

- Missing/corrupt DB or malformed JSON rows: keep quota output usable; do not turn unavailable telemetry into a false $0 measurement.
- Empty token workload: show replay values as unavailable rather than divide by zero; still render caps and request headroom.
- Zero overnight tokens but nonzero daytime tokens: use the modeled 30%/70% hybrid and label it modeled.
- Early monthly cycle with GLM-only spike: show informational cycle burn but do not trigger MiniMax/Kimi spend alarms.
- Live OpenCode probe can fail from provider/auth/quota issues; report its real output rather than claiming model activation from JSON alone.
- Rollback: restore only this task's hunks from `/tmp/opencode/minimax-m4-before/`, apply reviewed sources, and rerun focused tests. Preserve older Kimi work and unrelated dirty state.

## Verification Evidence And Review Notes

- Baseline focused tests: PASS, 7 tests, exit 0.
- Pre-task deployed/source SHA-256 matched for OpenCode JSON, `ai-pace`, and `fm-model-router`.
- RED: initial expanded suite produced 10 failures plus one missing-key error; the corrected zero-overnight reproducer then failed by assertion. Later output-width and fallback-label tests also failed before their fixes.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes -v` passes 20 tests, exit 0. `python3 -m unittest tests.test_fish_alias tests.test_check_fish_abbr tests.test_reserved_fish_shortcut -v` passes 28 tests, exit 0.
- Syntax/structure: Python compilation, `bash -n`, JSON assertions, rendered/live Fish syntax, `git diff --check`, compact ASCII output, and JSON adapter assertions pass. Compact benchmark rows wrap at 120 characters.
- Deployment: exact managed targets applied successfully. OpenCode JSON, `ai-pace`, `ai_pace_benchmark.py`, and router source/live SHA-256 pairs match. `sync-shortcuts` completed; fresh Fish shows all seven requested abbreviations and `ocz --variant low`.
- Live CLI: `ai-pace` and `ai-pace --model-bench` exit 0 and show MiniMax rate/cap tables, corrected direct replay ratios, rolling per-model spend, modeled hybrid, request/session headroom, informational cycle burn, and fallback order. Legacy `--kimi-bench` and plain ASCII checks pass. Live values are dynamic; after the provider probe, rolling MiniMax spend was $0.02 from one step and its guardrail remained untriggered.
- Live provider: `opencode run -m opencode-go/minimax-m4 "Reply with OK and your model ID."` returned `OK — minimax-m4`, exit 0.
- Tooling incident: `docs/postmortem/2026-12-14-minimax-m4-tooling-lookup.md` records implementation/tool failures and resolutions. Registered hash `4e885ca8de48a08517b71975e65619faa1b823c1b2e58817c5e7fb2cb743db85`, no-new-learning decision. Targeted check exits 2 only on pre-existing PipeWire reciprocal-link errors; unrelated ledger damage was not changed.
- Diff statistics: tracked task paths show 367 insertions and 41 deletions; three new files add 824 lines. This includes the pre-existing Kimi hunks in target files, not only this MiniMax follow-up. Independent review is pending. No commit or push performed; unrelated untracked paths still need owner disposition before any commit/push.
