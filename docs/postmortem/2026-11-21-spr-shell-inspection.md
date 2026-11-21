# Fish shortcut shell inspection under sandbox restrictions

During the spr shortcut setup, ordinary fish startup emitted read-only errors
for fnm and generated shortcuts. The probe resolved refresh-config, but it
could not establish whether live shortcut generation worked.

The postmortem lookup for fish startup and read-only fnm paths matched the
existing shell startup and path discovery guidance. The same symptoms were
recorded in the Firstmate shortcut inspection. Use an explicitly sourced,
no-config fish session with approved home access for activation. Chezmoi
reports the live directory catalog as unmanaged, so preserve it and merge
only the new row before refreshing. No new reusable guidance is needed.
