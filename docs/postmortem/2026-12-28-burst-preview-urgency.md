# Screenshot preview flashes workspace 4

Print leaves hidden workspace 4 urgent. The only urgent i3 client was
BurstPreview, with no WM_HINTS urgency flag. The memory search for
“BurstPreview urgency” found nothing. The wider “i3 urgency” search surfaced
unrelated display startup guidance. Reproduce on isolated i3 before changing
preview handling.

The original preview closed during inspection, invalidating its XID.
The local i3-msg formats get_config as text by default, so use raw IPC
JSON and select the current client instead of caching a prior XID.

Resolved. Direct i3 assignment marked the hidden preview urgent even with
no_focus. In Xvfb, replacing assignment with a class-specific for_window
move kept workspace 4 hidden and nonurgent. After refresh, validation and
reload, two live feh sample previews left the same active window and no
urgency on either the client or workspace. No change to other apps.
