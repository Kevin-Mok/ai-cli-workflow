# Sound Create

Add a discoverable blood-sound rendering skill to the managed catalog. Keep existing routing cases and unrelated config edits intact.

- [x] Compare the CLI, app and transcription skills. Record PASS in the linked admission notes and ledger shard because the index is at its byte cap.
- [x] Register the new path before scoped refresh. Verify the installed copy with cmp and quick_validate.py.
- [x] Render original MIDI with Blood 0.0.30 and blood-sound 0fd04b8. Confirm 48 kHz stereo and inspect the beat map.
- [x] Run the seven admission tests and trigger-eval --check. All passed, including the new routing case. Existing trim limits still fail and sync-vetted-skills lists the same 25 gaps.

Revert these entries together to roll back. Keep local audio and compiler output out of the skill.
