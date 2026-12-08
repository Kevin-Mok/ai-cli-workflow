# Clean Fish missed the installed Fortnite function

The first runtime check after refreshing `fn-progress` used `fish --no-config -c 'fn-progress'` and Fish reported `command not found`. The refresh and installed-file byte comparison succeeded. The failed probe delayed runtime evidence without changing user configuration.

Lookup for `fish no-config function command not found function path shell startup` was broad. A November 15 incident in the local postmortem archive records using an explicit function path in clean Fish, which applies to this probe.

Resolved. With startup disabled, this Fish process did not search the managed function directory. Prepending `~/.config/fish/functions` to `fish_function_path` in the clean process made the installed function and `cli-message` discoverable. The season view and the level 75 and 120 projections all ran successfully, with zero days to the goal at level 120. No shell startup or refresh code needed changing. Use an explicit function path when verifying managed Fish functions with `--no-config`.
