# Cross-workspace terminal paste

A wrapped command highlighted in one workspace did not paste in another.
Both X selections contained the command on inspection, but the top tmux buffer
held 23 different bytes. The source was plain Kitty. The
destination was a tmux shell, whose middle button read the older buffer.
Memory search for tmux primary clipboard middle click returned unrelated
pointer handling. No registered tmux clipboard fix matched.

On Xvfb, Kitty sent native drags only to PRIMARY. The old tmux binding
pasted old instead of fresh text. Kitty now sets both X selections.
The shell binding uses xclip and a temporary tmux buffer with bracketed
paste. Copy mode and mouse-aware apps keep their original handling.

Run scripts/executable_apply-terminal-paste from the dotfiles checkout.
The sync list excludes tmux, so the script installs just its binding.
The live server showed the new binding and Kitty reloads succeeded.
An isolated 45-column drag matched both selections and middle-click
inserted the intact line in a second Kitty running tmux and fish.
The original physical workspace switch remains untested.
