# ai-pace reverted default OpenCode from OpenDesign to OpenCode Go

## Symptom and impact

On 2026-12-21, after the default OpenCode config and `handoff-sa` were moved to
`opendesign/deepseek-v4.1-flash-eco`, `oc` still opened with
`opencode-go/deepseek-v4.1-flash`. The live `~/.config/opencode/opencode.json`
had reverted its `model`, `small_model`, and general/explore agent models to the
old OpenCode Go model.

## Lookup and evidence

Postmortem lookup query `opencode config overwritten ai-pace route opencode-go`
returned `local-opencode-free-flash-failover-routing`, which covers the older
free-Flash/Go failover routing design but not the OpenDesign default. Evidence:
`~/.config/opencode/opencode.json` had `opencode-go/deepseek-v4.1-flash` while
the repo source had `opendesign/deepseek-v4.1-flash-eco`; the fish `opencode`
function runs `ai-pace --route-opencode` before every launch, and the
`ai-pace-sync.timer` also calls `sync_if_due()`. `route_knobs()` in
`dot_local/bin/executable_ai-pace` returned `FREE_FLASH` or `GO_FLASH` for all
OpenCode default/subagent knobs. After the earlier scoped live reapply, the next
timer or launch overwrote the live config again.

## Cause

`ai-pace` still owned OpenCode routing as a free-Flash/OpenCode-Go switch and
did not know the new OpenDesign 1214 eco default. Every `oc` launch and 5-minute
sync rewrote the live default, small, general, and explore models to the free or
Go Flash model.

## Remedy

`route_knobs()` now pins all OpenCode route knobs to
`opendesign/deepseek-v4.1-flash-eco` regardless of the advisory free Flash pool.
The editor/overflow roles, OpenCode harness adapter, and routing context agree
on the OpenDesign default while preserving explicit `ocf` (free) and `ocd`
(paid Go) overrides. The updated `ai-pace` script and OpenCode config were
applied live.

## Verification

- Added a regression that seeds the live config with OpenCode Go and expects
  `route_opencode()` to write OpenDesign; it failed RED on the old code and
  passed GREEN after the fix.
- `python3 -m unittest tests.test_ai_pace_lanes` -> 104 OK;
  `python3 -m unittest tests.test_ai_pace_agy tests.test_ai_pace_mobile` -> 19 OK;
  `bash tests/test_handoff_sa.sh` -> PASS 5/5.
- Live `ai-pace --route-opencode` and `ai-pace --sync-if-due` left all four
  knobs in `~/.config/opencode/opencode.json` at
  `opendesign/deepseek-v4.1-flash-eco`.
- Plain fish `opencode run` returned `OPENCODE_OK`; `opencode session export`
  for that session showed `providerID: opendesign` and model id
  `deepseek-v4.1-flash-eco`.

## Remaining limits

The free-Flash-to-Go failover plugin and free/Go lane accounting remain for
explicit `ocf`/`ocd` launches; the default no longer switches automatically away
from OpenDesign.

Superseded in part on 2026-12-23: `plans/sa-free-flash-routing.md` moves the
`general` and `explore` subagent knobs to free 1214 while the free pool is open.
The editor `model` and `small_model` knobs stay on eco.
