# Keychron Q11 function row in Vim

Plain F4 stopped saving and exiting Vim. The effective Vim and Neovim mapping still ran `:xa`, and the live X11 map still contained F1–F12.

## Evidence and recovery

Read-only VIA protocol 11 queries showed media and system actions on the Mac base layer, with standard F1–F12 on the Mac Fn layer and Win base layer. The Win Fn layer held the media actions. The user reported that Fn+F4 exits Vim and that plain F4 works with the switch in Win. Fn+F4 alone does not change the keyboard’s default layer. Leave the physical switch in Win for plain F1–F12 by default. VIA readback also showed the same Windows, Alt and F24 Launcher assignments on both base layers.

The `Q11 F4 X11 keyboard function-row` memory search returned the earlier Q11 modifier-layer incident. Its method of comparing physical behavior with VIA layers applied. Its modifier-specific write was unnecessary here. The initial X11 query hit a display-access restriction in the workspace sandbox and succeeded with scoped access. An isolated synthetic Vim PTY probe timed out, so the user’s physical check supplies the end-to-end F4 evidence.

## Remaining verification

The physical check covered F4. The other eleven keys were verified by VIA readback. A reconnect or reboot was not observed. No firmware or application configuration was written.
