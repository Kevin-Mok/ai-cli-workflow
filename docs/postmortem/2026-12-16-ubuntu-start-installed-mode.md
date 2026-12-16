# ubuntu-start installed without executable mode

Scoped deployment of `ubuntu-start` copied its tracked non-executable mode onto the live helper. Restore executable mode, guard the source bit, and deploy with explicit executable permissions.

- Symptom: running `ubuntu-start` failed with `fish: Unknown command. '/home/kevin/scripts/ubuntu-start' exists but is not an executable file.` Exit 126.
- Impact: manual `ubs` launch path broken; i3 login would also fail to exec it.
- Evidence: `stat` showed source and live file both mode `664`; Git tracked `scripts/executable_ubuntu-start` as `100644`; prior live helper was executable. The scoped install used source mode directly.
- Lookup: postmortem-memory search `script mode executable bit install` returned `local-chezmoi-executable-attribute` and `ext-explicit-wrapper-shell`. Neither directly covered scoped installation preserving a non-executable source mode; existing operational drift guidance says compare exact permissions when reconciling managed targets.
- Cause: `scripts/executable_ubuntu-start` was tracked mode `100644` while deployed live as executable; the deployment command installed the source's `664` mode onto the live file.
- Resolution: add an executable-mode regression check to `tests/test_ubuntu_start.sh`, mark the tracked source `100755`, and reinstall the live helper with mode `775`.
- Verification: regression test failed on source mode `664`, then passed after `chmod +x`; `bash -n`, live `stat` both `775`, and live bytes match source. Manual `ubuntu-start` execution was not rerun because it launches desktop applications.
- Status: verified_fix; runtime activation checked through live permissions and matching bytes.
- Next: no code follow-up; avoid copying source permissions directly when scoped-installing runnable helpers.
