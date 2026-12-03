# Vesktop prelaunch update

Run the existing Debian updater before starting Vesktop from the terminal, i3,
the application menu, or a Discord link. Keep the app usable when a check or
installation fails.

## Scope and decisions

- The installed package is the amd64 Debian Vesktop package. The updater
  already checks the official download endpoint and installs via sudo.
- A user-local `vesktop` takes precedence on this machine's login PATH and
  preserves the i3 startup and Mod4+D commands and the `v` fish abbreviation.
  A desktop entry override is needed because the package's entry launches
  the executable by absolute path. Forward URLs and flags unchanged.
- Use Zenity as sudo's password prompt for non-terminal launches. Request
  authentication only when a newer version needs installation. Preserve
  normal terminal sudo. Bound release checks so an offline host can still open
  the installed version.
- Initial Git status includes unrelated edits in the README, smoke checks,
  i3 configuration, Vesktop settings, and other paths. Preserve those changes
  and apply only the new launcher, prompt helper, and updated updater and
  desktop entry.

## Progress

- [x] Capture the dirty baseline and identify the packaged desktop entry and launch paths.
- [x] Observe RED for update-before-launch. The updater fixture failed with the
  expected missing executable message before the wrapper was added.
- [x] Add the launcher, desktop entry, and sudo prompt integration.
- [x] Verify updater mocks, desktop entry rendering, and managed installation.
- [x] Document the manual launch and rollback checks.

## Verification and rollback

Run `bash tests/test_update_vesktop_script.sh`, ShellCheck, and validate the
rendered desktop entry with `desktop-file-validate`. In the live session, quit
Vesktop in the tray and reopen via terminal, Mod4+D, and the menu. With an
available upgrade, desktop launches should wait for authentication when sudo
requires it, then wait for installation. Cancel a prompt to verify the
installed version still opens.
An explicit `/usr/bin/vesktop` bypasses the wrapper. To undo the wiring,
revert the changed managed sources and remove the three added installed files
from the launcher, prompt helper, and desktop entry targets.

## Observed results

- The updater fixture passed for an already current install, a newer release,
  graphical sudo handoff, launch order, argument forwarding, and fallback.
  The Vesktop theme and isolated i3 login checks passed. An intermediate i3
  check timed out waiting for startup and passed on the next focused run.
- Scoped `chezmoi apply` and `chezmoi verify` succeeded for the four targets.
  The full refresh was avoided because it would also apply the unrelated
  managed changes visible in chezmoi status.
- `desktop-file-validate` succeeded and GIO resolved `vesktop.desktop` to the
  user-local desktop entry with `%U`. The live i3 process and no-config Fish
  both resolved the command to the installed wrapper.
- The installed updater's `--check` reported local version 1.6.9 and upstream
  version 1.7.2. Actual sudo authentication and package installation were
  reserved for the next user launch. No running app was interrupted.

## Review and handoff

The wrapper always delegates package work to the existing updater. The desktop
entry's identifier and URL placeholder match the packaged entry. The packaged
absolute path avoids invoking the wrapper recursively.

Cursor review prompt:

> Review Vesktop prelaunch wiring in the working tree against this plan.
> Check the launch order and argument handling, desktop sudo prompt and
> cancellation, and the scoped chezmoi targets. Run the listed fixture and
> flag any path that bypasses the wrapper.

Suggested commit subject is `feat(vesktop): update before launch`.

## Delivery milestone

`feat(vesktop): update before launch` is staged for delivery from a clean
worktree based on `origin/main`. Local `main` has unrelated commits and
uncommitted edits. Session scope comes from the captured pre-write Git status
and the observed changes in this session. The README, smoke checks, and
postmortem ledger include only their Vesktop hunks. The commit and push will
use the repository's normal privacy checks and hooks.
