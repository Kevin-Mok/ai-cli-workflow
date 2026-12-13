# i3 Q shell inspection sandbox warnings

A shell availability probe emitted startup warnings under filesystem restrictions. Use a no-config fish shell for focused refresh or request authorized live configuration writes outside the sandbox.

## Symptom, impact and evidence
`fish -c` could resolve refresh-config and chezmoi source-path (exit 0), but startup attempted writes to /run/user/1000/fnm_multishells and fish universal variables and emitted read-only warnings. No wallpaper behavior was changed by the probe.

## Lookup and applicability
Read postmortem-memory; query: fish read-only universal variable fnm_multishells. Broad shell/environment results did not establish a new defect. Existing filesystem restrictions directly explain the warnings. Also, chezmoi reports the migration-preserved live i3 config as not managed; source-only apply cannot update that file.

## Resolution and verification
Used fish --no-config with explicit helper sources under authorized filesystem access. refresh-config completed with exit 0. Applied only the Q substitution to the live preserved config; i3-msg reload returned success:true. i3 validation reports existing deprecated wheel_up_cmd/wheel_down_cmd directives; these are unrelated to Q. Initial scan incorrectly passed a file as --root; corrected to the postmortem directory and obtained the report hash. No new reusable learning beyond existing environment permission boundaries is needed. No physical keypress has been performed.

## Final runtime checks
An unprivileged i3 -C probe could not open /run/user/1000/i3/errorlog and exited -11; with authorized runtime-directory access it exited 0. A get_config reader initially assumed JSON from the ergonomic i3-msg default output; using -r returned raw JSON. The running i3 config then confirmed the requested dim/bright Q binding. No change to i3 or fish code was needed; these were diagnostic invocation limitations.
