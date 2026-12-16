# Discord router cutover on ubuntu-h7

Use the effective user unit to locate the live router. Stage the pinned release and an empty private outbox, replace the router atomically, then restart the user service. The optional planner switch takes effect when a fresh primary Firstmate session starts.

These are operator steps for the existing service account on `ubuntu-h7`, in fish, from any directory, with no sudo. Keep the same terminal for the shell variables. Stop if a command fails or a path differs from the expected layout.

## Install and restart the bridge

1. Locate the exact router from the effective unit and verify the baseline. The unit should invoke exactly one absolute `session-routing/router.py` with `serve`. The deployed Python files must be regular files owned by the service user.

set -g fm_artifacts /home/kevin/coding/firstmate/data/nightly-continuation/discord-upgrade-20261210
systemctl --user show --property=ExecStart --value firstmate-discord-bridge.service
set -g fm_router (systemctl --user show --property=ExecStart --value firstmate-discord-bridge.service | string match -ra '/[^ ;{}]+/session-routing/router\.py' | sort -u)
test (count $fm_router) -eq 1; and test -f "$fm_router"; and test -O "$fm_router"; and test ! -L "$fm_router"; and cmp -- "$fm_artifacts/workspace/router.baseline.py" "$fm_router"
set -g fm_routing (dirname (realpath -e "$fm_router"))
set -g fm_bridge_home (dirname "$fm_routing")
set -g fm_firstmate_home (dirname (dirname "$fm_bridge_home"))
set -g fm_sha a8941e8d5f7532fd905298880da58360330a1cf6
set -g fm_release "$fm_bridge_home/releases/$fm_sha"

2. Stage the three exact merged files as a fresh, read-only release. If the release path already exists, compare the three files against the artifacts and confirm that the release directory and files are owner-only before reusing it. Keep the old release for rollback.

set -g fm_release_stage (mktemp -d "$fm_bridge_home/releases/.a8941e8d.XXXXXXXX")
install -m 0500 -t "$fm_release_stage" -- "$fm_artifacts/merged/fm-discord-bridge.py" "$fm_artifacts/merged/fm-nightly-continuation.py"
install -m 0400 -t "$fm_release_stage" -- "$fm_artifacts/merged/fm_discord_gateway.py"
chmod 0500 -- "$fm_release_stage"
test ! -e "$fm_release"; and test ! -L "$fm_release"; and mv -T -- "$fm_release_stage" "$fm_release"
sha256sum -- "$fm_release/fm-discord-bridge.py" "$fm_release/fm_discord_gateway.py" "$fm_release/fm-nightly-continuation.py"

Expected SHA-256 values, in command order:

```text
06c9e10223b02ba8d81cfc5c6dca7ed513d39e26aed7878c28302100c5db1442
36705a2a8c91c569f1b1a114f9d0dab9bb79e347aca3a22252470c21a55ea87a
a004b4d2a1df49dbf899b7e1f3d89e54b09cc808a29176c5b1d0be2a2cffc092
```

3. Provision `session-routing/outbox` as an empty directory owned by the service user with mode `0700`. If it exists, confirm the checks print its path before proceeding. If the directory is nonempty, set that queue aside before cutover and create a fresh directory so a preexisting record cannot publish during the first poll.

set -g fm_outbox "$fm_routing/outbox"
test -e "$fm_outbox"; or mkdir -m 0700 -- "$fm_outbox"
test -O "$fm_outbox"; and test ! -L "$fm_outbox"; and test (stat -c %a -- "$fm_outbox") = 700; and find "$fm_outbox" -maxdepth 0 -type d -empty -print

4. Back up the current router beside it, install the candidate with the existing mode, and keep the printed backup path. Same-directory rename makes replacement atomic. Leave `active.json`, binding markers, locks, and journals in place.

set -g fm_router_backup (mktemp "$fm_routing/router.py.pre-a8941e8d.XXXXXXXX")
cp --preserve=mode -- "$fm_router" "$fm_router_backup"; and cmp -- "$fm_router" "$fm_router_backup"; and printf '%s\n' "$fm_router_backup"
set -g fm_router_stage (mktemp "$fm_routing/.router.next.XXXXXXXX")
cp -- "$fm_artifacts/workspace/router.next.py" "$fm_router_stage"; and chmod --reference="$fm_router" -- "$fm_router_stage"; and cmp -- "$fm_artifacts/workspace/router.next.py" "$fm_router_stage"; and mv -T -- "$fm_router_stage" "$fm_router"

5. Restart the user bridge service and check its unit state. The expected result is `active`. The restart uses the current binding and journal. The unit definition stays the same, so only the service process needs a restart for the bridge.

systemctl --user restart firstmate-discord-bridge.service
systemctl --user is-active firstmate-discord-bridge.service

## Roll back the bridge

Stop the service, then restore the saved file with another same-directory rename. If working in a new terminal, recover `fm_router` and `fm_routing` with step 1's path commands, and set `fm_router_backup` to the saved path. Keep the outbox and journals for reconciliation.

systemctl --user stop firstmate-discord-bridge.service
set -g fm_router_restore (mktemp "$fm_routing/.router.restore.XXXXXXXX")
cp --preserve=mode -- "$fm_router_backup" "$fm_router_restore"; and cmp -- "$fm_router_backup" "$fm_router_restore"; and mv -T -- "$fm_router_restore" "$fm_router"
systemctl --user is-active firstmate-discord-bridge.service

Expected safe rollback state is `inactive`. The legacy router can resume transcript mirroring, and its `seen` history will be stale after the new router has run. Keep it stopped if rollback must preserve explicit-only output. Restart the restored legacy service only after deciding to resume transcript mirroring and reconciling the old mirror cursor. If the candidate never ran and the old process is still running, restoring the old file alone rolls back the staged code.

## Optional startup planner switch

The planner is a local CLI that startup guidance points to. The merged file is already staged at `$fm_release/fm-nightly-continuation.py` by step 2. Switch only the exact planner path in `$fm_firstmate_home/data/captain.md`. Keep the previous path for rollback. Preserve the planner's existing snapshot and ledger arguments, and replace the pointer between Firstmate sessions so it cannot race another edit.

Set the old path below to the exact path currently named by the pointer. The Python command requires exactly one occurrence. It writes only the sibling staging file. Rename it over the original after that succeeds.

set -g fm_captain_doc "$fm_firstmate_home/data/captain.md"
set -g fm_old_planner '/absolute/path/currently/named/in/the/pointer'
set -g fm_new_planner "$fm_release/fm-nightly-continuation.py"
set -g fm_captain_stage (mktemp "$fm_firstmate_home/data/.captain.md.next.XXXXXXXX")
cp --preserve=mode -- "$fm_captain_doc" "$fm_captain_stage"; and python3 -B -c 'from pathlib import Path; import sys; p = Path(sys.argv[1]); old, new = (x.encode() for x in sys.argv[2:]); data = p.read_bytes(); sys.exit("Expected exactly one old planner path") if data.count(old) != 1 else p.write_bytes(data.replace(old, new, 1))' "$fm_captain_stage" "$fm_old_planner" "$fm_new_planner"; and mv -T -- "$fm_captain_stage" "$fm_captain_doc"

For planner rollback, repeat the staging and replacement with the last two Python arguments reversed. After either pointer change, end the current interactive primary normally and start a fresh Firstmate/Codex primary in the same home so startup reads the updated guidance. The bridge service restart is for the router cutover.
