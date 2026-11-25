# Q11 Ranger physical chord after refresh

Windows+Launcher+4 did not open Ranger when pressed on the Q11 after `rf` and an i3 refresh. Trace the physical key events, X11 modifier state and i3 dispatch to locate the failure.

## Initial evidence

Both base layers still store F24 at position 3 and Windows and Alt at positions 2 and 4. The installed and loaded i3 configuration still contains the Launcher binding. The core X11 map lists F24 on Mod3. The screenshot directory is readable on its ext4 mount. The earlier synthetic XTEST probe exercised the core map and i3, leaving the physical Q11 input path unverified.

The postmortem search for `Q11 Launcher F24 i3 reload Xmodmap refresh-config` surfaced the preserved-target and i3 execution-path findings. Both are relevant diagnostic precedents. The current readback rules out a missing installed binding and calls for evidence from the Q11 device itself.

## Status

The two Q11 XInput keyboard maps both list F24 at keycode 202 in Mod3, matching the core map. The VIA definition confirms row 5, column 3 is the physical key between Windows and Alt. A raw XTEST sequence of keycodes 133, 202 and 13 in that order opened a new Ranger process in the exact screenshots directory on workspace 4 after the reported refresh. Focus returned to its original workspace.

The user confirmed the first attempt still failed. The first two timed XI2 traces recorded no Q11 key events, so they did not capture that attempt. A later trace captured the physical Q11 sending 133, 202 and 13, with the releases in reverse order. The user confirmed that this press opened Ranger. No keyboard or i3 configuration changed during the diagnosis.

The shortcut is physically verified in the current session. The cause of the earlier failure remains unconfirmed. If it recurs, capture the failed chord and compare it to the successful trace before revising the mapping.
