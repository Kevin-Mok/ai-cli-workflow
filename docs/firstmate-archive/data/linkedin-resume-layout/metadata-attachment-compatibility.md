# Attachment CLI version compatibility

Symptom: the authorized gh-axi image upload returned VALIDATION_ERROR because installed gh2.86.0 is below the required2.99.0. No remote body or attachment changed in that refused call. No tool installation/update, login or config change was attempted.

Lookup: postmortem-memory query `gh attach requires gh 2.99` found terminal/version findings, none applicable to GitHub attachment compatibility. Evidence is metadata-upload.txt and the actual `gh --version` result.

Resolution: the successful CI support/Python PNGs are byte-identical (SHA-256) to the synthetic preview attachments already published on the merged source change. Inspected the supplied hosted-proof PNGs and compared their hashes to the original public attachment evidence. Reuse those existing public URLs through supported gh-axi body edits; do not bypass the version guard or upload private artifacts. Metadata readback will confirm both URLs and the CI proof link.

Canonical incident registration remains Firstmate-owned under this lane's outside-write restriction; this task changes delivery metadata only and creates no source files or commits.
