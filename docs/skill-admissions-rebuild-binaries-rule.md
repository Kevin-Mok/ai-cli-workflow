# Rebuild local binaries after code changes — PASS (2026-12-26)

Explicit user request ("rmbr to always rebuild local binaries when updated in
a.md lc"). Value5, uniqueness2. The same task must rebuild and install the local
binary or command after a code change, so a checked-in fix never stays dormant
in the checkout while the stale install keeps the old behaviour.

Closest precedents: existing:lean-admission-rule (only JSON-whitelisted
standing rule), `verification-before-completion` (proof before claims, but not
activation) and `reusable-script` (build/install scripts, but no rebuild duty).
None owns activation of an already-verified local binary.

Measured rule addition to `AGENTS.md` § Verification And Completion:
239 UTF-8 bytes / 59.75 recurring tokens; body0, weighted cost 59.75,
score = (2×5+2)/0.5975 = 20.08. Trigger-first wording names the rebuild action
and the example command. No skill or trigger-routing change, so
`vetted-skills.md` is unchanged.

Exception: the canonical file stays over the historical 9KB/150 budget before
and after; disclosed user-directed exception. Recorded before adding.
