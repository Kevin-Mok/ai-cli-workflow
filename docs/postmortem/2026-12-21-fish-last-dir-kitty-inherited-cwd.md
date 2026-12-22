# Fish terminals keep a kitty-inherited cwd instead of `last_dir`

New fish terminals opened from an existing kitty window started in that
window's directory (here `~/Pictures/Backgrounds`) instead of the shared fish
`last_dir`. This report records the symptom, cause, fix and verification so the
startup contract is not regressed again.

## Symptom

- Reported: new fish terminals open in `/home/kevin/Pictures/Backgrounds`
  instead of the last directory used in another fish terminal.
- Impact: directory context leaks between kitty windows; the universal
  `last_dir` restore silently stops working whenever another window is focused
  elsewhere.
- Status: fixed in `dot_config/fish/config.fish.tmpl` and applied live.

## Evidence

- Live universal state was correct before the fix:
  `SETUVAR last_dir:/home/kevin/linux\x2dconfig` in
  `~/.config/fish/fish_variables`, so `last_dir` itself was not stale.
- The startup line was gated on the home directory only:
  `test "$PWD" = "$HOME"; and ... builtin cd "$last_dir"`.
- kitty new OS windows and splits start their shell in the focused window's
  directory. `kitty --help` (0.49.2) confirms `-d, --working-directory` for
  explicit launches; kitty's default inheritance then reaches fish as `$PWD`.
- Reproduced with the old predicate in a kitty-shaped environment:
  `KITTY_WINDOW_ID=1 fish -i` started in `~/Pictures/Backgrounds` stayed there
  even though `last_dir` pointed at a valid directory. The same shell started in
  `$HOME` did restore `last_dir`.

## Cause

The restore predicate treated every non-home starting directory as an
intentional launch (`tmux -c`, `treehouse get`, firstmate workers). An inherited
kitty window cwd is not intentional, so a focused window left in
`~/Pictures/Backgrounds` overrode `last_dir` for every new window and split.

## Remediation

- The restore block now runs for interactive shells when the start directory is
  `$HOME` or when `KITTY_WINDOW_ID` is set and `TMUX` is not, keeping explicit
  `tmux -c` and non-interactive `fish -c` launches in their own directory.
- The block is marked `# last_dir restore [[[ #` ... `# ]]] last_dir restore #`
  so tests execute the real shipped predicate.
- Applied live with `refresh-config`.

## Verification

- `python3 -B -m unittest tests.test_fish_startup -v` passes, including new
  cases for an inherited kitty cwd, `$HOME` without kitty, `TMUX`, an explicit
  launch outside `$HOME`, a non-interactive shell and a missing `last_dir`.
- The same cases were run with the old predicate first; the inherited kitty
  case stayed in `~/Pictures/Backgrounds` (RED) and now lands on `last_dir`.
- Live check after patching `~/.config/fish/config.fish`: an interactive fish
  started in `~/Pictures/Backgrounds` with `KITTY_WINDOW_ID` set printed the
  current universal `last_dir`, `fish -n` on the live config passed, and a
  plain `fish -c true` exited 0.

## Remaining limits

- An explicit `kitty -d DIRECTORY` launch is still redirected to `last_dir`,
  because kitty exposes no variable that distinguishes it from an inherited cwd.
  Explicit launches through `tmux -c` or non-interactive shells are preserved.
- tmux panes inside a kitty window keep the pane start directory, by design.
- Other terminal emulators without `KITTY_WINDOW_ID` keep the home-or-explicit
  behavior.
