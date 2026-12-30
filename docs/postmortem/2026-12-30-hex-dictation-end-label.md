# Hex dictation ended with a "dictating" popup

Reported: the Hex dictation key binding looked broken, and the end of a
dictation still said `dictating`; it should say `dictated`.

## Evidence

- `dunstctl history` held 14 Hex entries and every one read `dictating`,
  including entries written immediately after a stop.
- Live reproducer: `/home/kevin/scripts/hex-dictation --plain status` read
  `idle`; `DISPLAY=:1 xdotool key --clearmodifiers Menu` started recording and
  the newest popup read `dictating`; a second press left status `idle` at
  +4 s while the newest popup still read `dictating`.
- The bindings themselves fired: bare `Menu` and `Mod4+Shift+space` each
  toggled a recording, and `i3-msg -t get_config` showed both.
  `Mod4+Menu` (Speechnotes) was intact.
- `bash tests/test_i3_speechnotes_dictation_binding.sh` was already red at
  HEAD: it still asserted the pre-`231dcf9f` bare-`Menu` Speechnotes binding
  and literal `/home/example` paths instead of `{{ .chezmoi.homeDir }}`.

## Cause

`hex-dictation` ran the action and then read the resulting status, so a stop
whose follow-up status still reported the finishing capture produced the
`recording` label `dictating`. Nothing distinguished a start from an end.

## Remedy

`action_label(action, before, after)` picks the label from the pre-action
state: a stop, or a toggle that began from `recording`, reads `dictated`;
`cancel` from recording reads `cancelled`; everything else keeps the state
label. The block-click path uses the same label, and the i3 binding test now
asserts the current bindings and templated paths.

## Verification

- `python3 -m unittest tests.test_hex_dictation`: 19 tests pass, including the
  start `dictating`, stop `dictated` (lagging and transcribing follow-up
  states), cancel `cancelled`, and block-click cases.
- `bash tests/test_i3_speechnotes_dictation_binding.sh` exits 0.
- Live after `refresh-config scripts/executable_hex-dictation`: `Menu` start
  popup `dictating`, `Menu` stop popup `dictated`, status back to `idle`.

Limits: transcription keeps its own `transcribing` block label; only the
notification names the end. The lookup (`postmortem_memory.py search
"dictation notification says dictating after stop"`) returned no applicable
prior finding (nearest hits were clipboard and console readiness), so this
report records a no-new cross-project remedy for the ledger.
