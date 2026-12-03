# Vesktop shortcut probe hit read-only Fish startup paths

The Vesktop launch task used normal Fish to inspect the current command
resolution. Fish startup tried to write to fnm's runtime directory, Fish
universal variables, and the generated alias catalog. The sandbox denied
those writes even though Fish printed the command resolution and exited zero.
The probe did not activate any Vesktop change.

The postmortem-memory search for `fish startup read-only filesystem fnm universal
variables aliases` surfaced general startup and transport findings. The
November 24 ChatGPT updater report independently documents this exact startup
pattern and the no-config workaround. No additional reusable finding comes
from the Vesktop probe. Verification will use no-config Fish and scoped managed
targets to avoid unrelated startup and configuration writes.

No-config Fish resolved the installed launcher after the scoped apply. The
temporary chezmoi attempt also hit its read-only default state database and
needed pre-created target parents. A disposable state file and target
directories let the staged apply pass. Scoped live apply and verification
succeeded under the home-write approval. The live GIO probe initially
compared an executable field with its literal desktop-entry quotes. Parsing
the complete command line verified the user launcher and URL placeholder.
ShellCheck reported an existing intentional dpkg formatter string (SC2016)
and two weak negated commands in the existing up-to-date test (SC2251).
Verification excluded SC2016 for the updater only. The test now fails
explicitly if an up-to-date run downloads or installs a package.

The final regression run also saw an isolated i3 fixture startup timeout.
The memory search for `isolated i3 login startup timeout xvfb test` surfaced
an i3 workspace quoting incident involving a different symptom. The focused
workspace test passed without a timeout change. No cause was established and
no new guidance was inferred from the retry.
