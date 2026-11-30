# Dust cutoff preparation errors

Two lookup commands and draft patches failed while identifying and updating
the Sprite Dust cutoff. The managed command and user data were unaffected.

Starting Fish normally triggered startup code that tried to write to read-only
home and runtime paths. The Taskwarrior probe also reported access error 30.
Static reads avoided those writes and the README located the relevant command.
Draft patches referenced incorrect context and were rejected before writing.
The replacement patch uses context read directly from the plan and tests.

The incident search used `fish symlink read-only file system sandbox` and
`apply_patch failed to find expected lines hunk context`. The existing
path-discovery guidance applies to the lookup. The rejected drafts yielded
no new instruction beyond reading exact context before editing.
