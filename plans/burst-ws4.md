# Preview Print captures on workspace 4

Print currently saves a PNG without updating the viewer. Route only this binding through the shared screenshot helper. Use Burst's reported path, replace only the dedicated feh window and assign it to the named fourth workspace. Keep clipboard behavior and focus. Leave other captures and unrelated notification edits alone.

- [x] Confirm the missing binding and reproduce with the screenshot test.
- [x] Test success, cancellation and black background. Apply script and i3 rules.
- [x] Check two captures in isolated i3, then verify the live preview and staged scope.

A failed capture must leave the previous preview intact. Roll back by restoring the direct Burst binding and removing the class assignment and helper mode.

The binding assertion failed before the edit. Both `python3 tests/test_i3_screenshots.py` and `bash -n scripts/executable_i3-screenshot` passed afterwards. In an 800×600 Xvfb i3 session, Print drags produced 160×110 and 240×110 clipboard PNGs, one updated WS4 window and unchanged WS1 focus. The second red image had RGB 0,0,0 at (400,40) and (400,550). The live config passed i3 validation and reload. The current PNG opened on WS4 with the new class. The smoke test covers repetition and cancellation.
