# Handoff: diagnose Bose + Polk PSW10 audio

Written: 2026-12-16. Overview: isolate the PC source, clean up Lepy amp wiring, and test the Polk subwoofer before judging any speaker.

**Deliverable:** a clean, repeatable diagnosis of silent Bose speakers and Polk subwoofer, plus fixes for front-jack static and intermittent JBL aux playback. **Verdicts:** 2 failed, 2 open, 1 unknown.

## Goal and Done Criteria
Goal: restore clean stereo playback through the Bose speakers and Polk PSW10; remove PC front-jack static and JBL aux dropouts.
- DC1: Known-good source reaches Lepy with no static or dropouts.
- DC2: PC front-jack static and intermittent JBL aux are isolated or fixed.
- DC3: Lepy terminals have clean, correct channel wiring with no shorts.
- DC4: PSW10 powers on, has volume above minimum, and plays bass from direct line-in.
- DC5: Bose speakers and sub play cleanly together on intended path.

## Constraints
- Power off Lepy; unplug 12 V supply before touching terminals.
- Never join Lepy `L-` and `R-`, or ground either negative: BTL outputs are not common ground.
- Preserve existing repo edits; change only this handoff.
- Keep original photos unchanged.

## Decisions
- Check PC source/cables first: static and JBL aux dropouts suggest bad 3.5 mm plug, jack, or cable.
- Rewire intended path: PC rear line-out -> 3.5 mm-to-RCA -> Lepy RCA input -> PSW10 bottom speaker-level input -> Bose from PSW10 top speaker-level output.
- Test each Bose alone at amp; test sub directly from phone into `LINE IN`.

## Current State
- Investigation only; no hardware changed or listened to.
- Photos: sub volume at `MIN`; only bottom-row inputs wired; Lepy terminals have doubled wires and stray copper.
- Confirmed available: `wpctl`, `speaker-test`, `alsamixer`.

## Evidence and Failed Attempts
- DC1 — open — no listening test — run PC tone test in action 2.
- DC2 — open — user reports front-jack static and JBL aux playing 50% of time — swap cable; test rear jack.
- DC3 — failed — photo shows doubled wires and loose strands near adjacent terminals — power off and rewire.
- DC4 — failed — photo shows volume near `MIN`; green LED only proves AC power — raise volume; test line-in.
- DC5 — unknown — no combined playback test — finish DC1–DC4 first.

## Artifacts
- [speaker-back.jpg](/home/kevin/Downloads/speaker-back.jpg): Lepy LP-2020A terminals and RCA input.
- [subwoofer-back.jpg](/home/kevin/Downloads/subwoofer-back.jpg): Polk PSW10 controls and terminals.

## Blockers
- None — no missing access; faults need hands-on tests.

## Ordered Next Actions
1. Owner: user — Action: Power off; connect one Bose alone to Lepy `+R/-R`, then `-L/+L`, using clean single wires and no sub. — Expected: each Bose plays cleanly alone. — Stop if: protection trips or silence remains.
2. Owner: user — Action: Play `speaker-test -c 2 -t sine -f 440 -D default` via PC rear green jack and known-good cable; check `wpctl status`, `alsamixer -c 0`. — Expected: clean left/right tone. — Stop if: rear jack also cuts out.
3. Owner: user — Action: Set PSW10 volume 10–11 o'clock, low-pass 80–100 Hz, phase `0`, switch `ON`; connect phone to `LINE IN`. — Expected: sub plays bass alone. — Stop if: no bass at higher volume.
4. Owner: user — Action: Rewire PC rear -> Lepy -> PSW10 inputs -> Bose from PSW10 outputs, matching `+R/-R/-L/+L`. — Expected: Bose and sub play together. — Stop if: hum, protection, or silence.
5. Owner: agent — Action: Update this file's DC statuses and evidence after each test. — Expected: all criteria met or exact failure recorded. — Stop if: unrelated hardware damage appears.

Resume prompt: `Use context-handoff: read docs/handoffs/2026-12-16-bose-polk-audio-diagnosis.md, inspect both photos, continue with Ordered Next Action 1, and update DC statuses and evidence.`
