# Move Redshift and compact the i3 bars

Move the desktop thermometer to the first status position on `DVI-D-0`. Keep full volume and date displays when space permits. On crowded bars, show volume as its device icon and number without a percent sign, and show the date as time alone.

## Scope and decisions

The live desktop reports `DVI-D-0` at x=0, `DP-2` at x=2048, and `HDMI-0` at x=5888. Move desktop Redshift to the left bar only and keep it on the X1 Carbon internal display. Keep the existing click handlers and DP-2 music sizing. Prefer compacting the date, then volume, before hiding the date in the adaptive DP-2 layout.

The checkout already has user changes, including `README.md`, `docs/smoke-tests.md`, and the i3 template. Edit only the relevant documentation hunks and leave the i3 template alone. This host excludes `.config/i3blocks/` from chezmoi, so apply only the matching live changes and preserve local content. To roll back, restore the affected hunks and reload i3.

## Checklist

- [x] Capture repository and desktop state. Reproduce the old center block order against the new expectation.
- [x] Reproduce the missing compact formats and DP-2 fallback.
- [x] Update the bar templates, status scripts, README, and smoke checks.
- [x] Run the i3blocks regression tests and inspect the live status streams after reload.

## Verification and review

- `python3 -m unittest discover -s tests -p 'test_i3blocks*.py'` went from expected order and compact-format failures to 80 passing tests. The layout pressure test confirmed that the icon-only volume label leaves room for time.
- `python3 -m unittest discover -s tests -p 'test_redshift*.py'` passed all 13 tests. Bash and sh syntax checks passed for the volume and calendar helpers.
- The live files were backed up to `/tmp/i3-redshift-compact-409846k8` and updated in place. `i3-msg reload` reported success. The three installed status streams emitted, in order, Redshift/DND/volume/calendar on DVI-D-0, volume/music/calendar on DP-2, and volume/calendar on HDMI-0. The installed helpers returned an icon-only volume and time-only calendar on their second lines.
- Desktop and simulated X1 Carbon template rendering each placed Redshift first on the expected bar. Checked crowding with the layout regression test. Physical crowding and real thermometer scroll gestures remain manual checks.
- Follow-up changed compact volume from its icon to digits only. The device-format test failed across four devices before the change. Afterward all 80 i3blocks tests and the volume Bash syntax check passed. Reloaded live i3 and confirmed the left and 4K i3blocks configs both emit `54` as compact text while the helper still emits `🔉54%` as full text. The previous live helper is at `/tmp/i3-volume-number-n_nl2ge1/volume`.
- The final format restores the device emoji beside the compact number. Before the change, the updated device-format test failed across all four devices. After reload, the live helper emitted `🔉51%` and both the left and 4K i3blocks configs emitted `🔉51` as compact text. The previous live helper is at `/tmp/i3-volume-emoji-dpogxwtp/volume`.

## Follow-up for all monitors

Show the shared thermometer first on every configured bar, including the
laptop and an external display. Preserve existing bar routing, block order
after the thermometer, and the status wrapper that queues wheel events.
The source templates and docs already have local edits. Keep edits scoped to
the Redshift stanzas and their documentation. For rollback, restore those
hunks and the affected installed config backups, then reload i3.

- [x] Reproduce the order failure across the three bar templates.
- [x] Make Redshift unconditional and first, then update the README and smoke checks.
- [x] Verify the rendered configs, run i3blocks and Redshift tests, and check the live bars after reload.

Postmortem lookup for “i3blocks missing Redshift middle bar” found the verified
wheel-queue finding. It applies to interaction through the existing wrapper.
The missing block comes from the selected 4K config, which begins with volume,
so the remedy leaves the wrapper in place.

The pre-change rendered config check exited 1. Both the middle and main
desktop bar configurations started with volume. The secondary started with
Redshift.

- After the change, `chezmoi execute-template` rendered Redshift first and
  exactly once in all three configs. The i3blocks suite passed 80 tests and
  the Redshift suite passed 13.
- The expected `refresh-config` conflict guard stopped on the local 4K
  template target. The scoped live update backed up the two changed files
  to `/tmp/i3-redshift-all-bars-_2kodal4`, then `i3-msg reload` succeeded.
- Live i3 IPC showed bars on HDMI-0, DVI-D-0, and DP-2. Their installed
  status commands each emitted Redshift first at 2300 K. Physical monitor
  inspection and wheel gestures remain manual.

## Follow-up for crowded 4K and left bars

Keep Redshift and volume visible ahead of the clock and music on DP-2.
Shorten the date to time to make room for music, then hide music when its
playback marker and ellipsis cannot fit. Compact volume only if space still
runs out, and hide the clock if necessary. On DVI-D-0, show Redshift, the
full notification label, volume percentage, and calendar when they fit.
Use the notification emoji, compact volume, and time-only short forms when
workspace buttons make the full labels too wide.

The initial Git status already included edits to the wrapper, secondary
template, tests, and docs. Keep those edits and preserve the local secondary
config's comments. The first attempt made compact volume and time the left
defaults. The user clarified that these are fallbacks and supplied a
screenshot of three workspace buttons with room remaining. Keep desktop
and laptop defaults full. The left bar measured 1,525 px of full labels in
1,526 px of available width, and i3bar still displayed its short forms.
Reduce the secondary config's per-block trailing padding by 10 physical
pixels to fit the full labels. Keep the native width-triggered short forms.
Roll back the affected source hunks and restore
the corresponding live backups before restarting the status processes.

- [x] Exercise 4K layout pressure and the rendered secondary config through
  the existing Python tests and real i3blocks scheduler, and observe RED.
- [x] Retest full labels and retained short forms on the left. Update the
  wrapper for 15 px secondary padding and keep 25 px on the other bars.
  Update the notification short form, README, and smoke checks.
- [x] Verify the regression suite, refresh the configuration, and inspect
  the installed status feeds and running bars after restart.

### Verification and review

- The initial RED run hit nine expected assertions. After the clarification,
  the left scheduler assertion expected full text and rejected the forced
  compact forms. The DPI fixture then failed with secondary `border_right`
  18 instead of 11 at 135 DPI.
- `python3 -m unittest discover -s tests -p 'test_i3blocks*.py'` passed 82
  tests. The `test_redshift*.py` suite passed 13, DND Bash syntax passed,
  and `git diff --check` passed.
- A scoped `refresh-config` applied the i3blocks scripts without running
  global shortcut sync or applying unrelated pending files. The live secondary
  config was restored to its pre-task bytes, including its local comments.
  `i3-msg restart` succeeded. A bar-only capture verified `Notis`, `42%`,
  and `Sat 11/28 13:57` with three workspace buttons on the left. All three
  wrappers had fresh PIDs. The final restart preserved workspace placement
  and focus. An earlier restart closed an empty workspace on the left.
- An isolated 2048 px Xvfb i3bar using the real wrapper and i3blocks ran
  full → compact → full as a workspace label acquired and released width.
  The 4K crowding sequence was verified by layout tests. Crowding and click
  gestures were not exercised on the user's live desktop.
- Restore the affected live files from `/tmp/i3-status-priority.akCDu4ym`
  and restart i3 to roll back. Existing i3bar startup-recovery guidance
  explained why reload retained the previous status processes.
