# School tmux shortcuts fail to open

Ctrl+Shift+F1 and Ctrl+Shift+F2 should open the school tmux sessions in Kitty on i3 workspaces 1 and 2. Both shortcuts reportedly fail.

## Initial evidence

Live i3 is in default mode and has both bindings. Ctrl and Shift still appear in the modifier map. Both commands ask Fish to run `tmux-attach`, which attempts to attach and then falls back to creating the named session. The initial default tmux query found no socket at `/tmp/tmux-1000/default`.

The search for `i3 Control Shift F1 F2 tmux attach school shortcuts no terminal` returned tmux shortcut and Kitty findings. The earlier [school-2 incident](2026-10-22-school-2-scrollbar-preparation.md) is relevant for its desktop PATH and separate tmux server checks. Inspect the current socket, inherited terminal environment and dispatch before changing either binding.

i3's inherited PATH selects the installed modern Kitty and system Fish and tmux. Fish resolves the expected function. No running tmux process or alternate socket was visible, and no saved school session snapshot was found in the usual tmux-resurrect locations. The first IPC event probe timed out waiting for the subscription acknowledgement before it sent any key. The `i3 IPC subscription acknowledgement readiness stdout pipe stdbuf` lookup identified the existing raw IPC readiness finding. Use an unbuffered subscription in the next probe.

## Recovery and verification

The next live probe verified attachment through tmux client counts and focused workspaces. Replaying both existing bindings created and attached fresh, one-window `school` and `school-2` sessions. The user confirmed a window opened. The absence of the previous tmux server was observed directly. Its exit and the cause of the original physical miss are unconfirmed.

The user requested `rf` and an i3 reload. Fish resolved `rf` to `refresh-config`, which reported `REFRESH COMPLETE` and exited 0. The installed i3 file passed `i3 -C` with known wheel-binding deprecations. The reload and loaded-file comparison passed. The tmux PID remained 1165278. Synthetic Ctrl+Shift+F1 and Ctrl+Shift+F2 then added a client to the intended session on workspaces 1 and 2 respectively. Focus returned to the starting workspace.

VIA readback shows brightness on the two top-row keys in the Q11 Mac base layer and F1/F2 on its Fn layer. On the Win base layer the keys send F1/F2 directly. No binding or keyboard mapping edits were needed for the verified X11 path.
