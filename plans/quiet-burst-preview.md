# Quiet screenshot previews

Keep Print saving, copying and replacing the WS4 preview without stealing
focus or flashing the bar. Preserve unrelated alerts and dirty files.

- [x] Identify the urgent client in the live i3 tree.
- [x] Reproduce with real feh on isolated i3 and test a scoped fix.
- [x] Apply and check live. Roll back by restoring the previous preview rule.

The old assignment failed the new rule assertion and produced urgency in
Xvfb. The class-specific move passed python3 tests/test_i3_screenshots.py,
bash -n scripts/executable_i3-screenshot and i3 -C -c ~/.config/i3/config.
After scoped refresh and i3-msg reload, two sample feh previews preserved
the active XID and left hidden WS4 nonurgent. For a manual check, press
Print twice from another workspace and confirm the latest image on WS4.
The capture and clipboard code stayed unchanged.
