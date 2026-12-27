# BloodDisk fails before opening a folder

The launcher exited 2 on a Pixel folder with spaces. Its default checkout moved under official/.
The mounted folder exists. A dry run reproduced the missing checkout before launch.
Memory search for "blooddisk --dir no folder" surfaced unrelated fish working-directory advice.
No stored BloodDisk fix matched.

The launcher now tries the upstream checkout under official/ when the former path
is absent. Explicit --dir and BLOODDISK_DIR still take priority. Refreshing the
managed launcher fixed the original command. All 30 tests passed. The dry run
preserved a single folder argument and X11 listed the BloodDisk window.
Scan completion was outside this check. Future moves can use --dir.
