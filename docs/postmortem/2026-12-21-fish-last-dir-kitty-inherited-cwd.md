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
  `$HOME`, when `KITTY_WINDOW_ID` is set and `TMUX` is not, or when a tmux
  binding exported `FISH_RESTORE_LAST_DIR`, keeping explicit `tmux -c` and
  non-interactive `fish -c` launches in their own directory.
- `dot_tmux.conf` now starts new windows and splits with
  `-e FISH_RESTORE_LAST_DIR=1` (`M-w`, `M-Enter`, `v`), so tmux-created shells
  also restore `last_dir`. New tmux panes inherit the focused pane's directory,
  so inside tmux the old predicate kept that directory forever.
- The block is marked `# last_dir restore [[[ #` ... `# ]]] last_dir restore #`
  so tests execute the real shipped predicate.
- The fish config and `~/.tmux.conf` are preserved migration targets that
  chezmoi does not deploy, so both live files were patched directly and
  `tmux source-file ~/.tmux.conf` reloaded the bindings.

## Verification

- `python3 -B -m pytest tests/test_fish_startup.py -q` passes (9 tests, 11
  subtests), covering an inherited kitty cwd, `$HOME` without kitty, plain
  `TMUX`, `TMUX` with `FISH_RESTORE_LAST_DIR`, an explicit launch outside
  `$HOME`, a non-interactive shell, a missing `last_dir`, and the three
  `dot_tmux.conf` bindings exporting the marker.
- The same cases were run with the old predicate first; the inherited kitty
  case stayed in `~/Pictures/Backgrounds` (RED) and now lands on `last_dir`.
- Live check after patching `~/.config/fish/config.fish`: an interactive fish
  started in `~/Pictures/Backgrounds` with `KITTY_WINDOW_ID` set printed the
  current universal `last_dir`, `fish -n` on the live config passed, and a
  plain `fish -c true` exited 0.
- Live tmux check after `tmux source-file ~/.tmux.conf` and the fish patch: a
  probe session created with `-c /home/kevin/.password-store` kept that
  directory, while `tmux split-window -h -e FISH_RESTORE_LAST_DIR=1` and
  `tmux new-window -d -e FISH_RESTORE_LAST_DIR=1` both landed in
  `last_dir` (`/home/kevin/coding/b-christmas-card-26`). `tmux list-keys`
  shows the three bindings carrying the marker.

## Remaining limits

- An explicit `kitty -d DIRECTORY` launch is still redirected to `last_dir`,
  because kitty exposes no variable that distinguishes it from an inherited cwd.
  Explicit launches through `tmux -c` or non-interactive shells are preserved.
- tmux panes created outside the `M-w`, `M-Enter` and `v` bindings, or with
  `tmux -c DIRECTORY`, keep their start directory by design.
- Other terminal emulators without `KITTY_WINDOW_ID` keep the home-or-explicit
  behavior.
