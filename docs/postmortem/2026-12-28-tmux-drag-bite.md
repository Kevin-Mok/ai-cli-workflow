# tmux drag did not reach Bite

A ws2 drag highlighted text but left paste stale. The live release bindings
only stop selection. Managed Bite disables automatic PRIMARY mirroring.
Search for “tmux selection bite clipboard” found local-tmux-foreground-group-members
for explicit keyboard copy. No registered tmux clipboard fix covers release.
Check both selections on an isolated display before changing the binding.

The isolated emacs drag left PRIMARY at the seeded old value. Copying after
stop-selection with copy-pipe-no-clear preserves selection and edge parking.
Redirect xclip stdout so the background owner cannot delay EOF for bite put.
With that change both emacs and vi delivered identical bytes to PRIMARY,
CLIPBOARD and the tmux buffer on Xvfb with copy=false.

Run ~/linux-config/scripts/executable_apply-tmux-drag-copy to install the two
release bindings without restarting tmux. A physical workspace switch remains
untested. This local integration needs Bite running and xclip installed.
