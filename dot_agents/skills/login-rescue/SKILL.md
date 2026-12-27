---
name: login-rescue
description: "Use when the login screen, GDM, bouncer or the desktop session is broken, frozen or missing, or when asked to revert to the Ubuntu login or start i3 directly: runs login-rescue."
---

# Login rescue

Run `login-rescue status` first. Stop if the command is unavailable or status fails. Never edit PAM, GDM or GRUB files by hand.

- To restore Ubuntu login now and at boot, run `login-rescue ubuntu`. Ask first if a bouncer desktop is open or might be open. The command closes that session.
- To start i3 for this boot, run `login-rescue i3`. Follow any directions to return to an existing desktop.

Check the exit code and run `login-rescue status` again. Report failed steps. Ask the user to confirm the screen works.
