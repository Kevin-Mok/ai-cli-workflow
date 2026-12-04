# Clean local delivery

Keep Git status useful during commit and push. Review loose files, preserve
authored work, ignore recurring outputs by exact path, and keep related
incident evidence accessible after a Firstmate worktree is retired.

## Scope

The canonical Codex delivery reference carries the rule that AGENTS.md already
loads before commits and pushes. The README and smoke check explain how the
rule applies. The six generated Lavish demo outputs have exact ignore paths.
The authored demo page and verifier remain eligible source.

This delivery starts from the current remote main in an isolated checkout.
The existing primary checkout has unrelated work and diverging history.
Use the isolated branch for the scoped push. Preserve the primary work and
history.

## Checklist

- [x] Confirm the current remote base and capture the original checkout state.
- [x] Carry forward the reviewed delivery rule and six scoped ignore entries.
- [x] Register six reviewed Firstmate findings and the two verified incident
  reports using the stable Firstmate checkout as the source.
- [x] Check both report hashes and aliases, the generated and authored path
  behavior, README coverage, and the exact staged privacy scan.
- [ ] Commit the scoped changes and verify the branch on the configured remote.

## Verification and rollback

Run the postmortem memory check for both reports from the isolated checkout.
The result must include zero changed, new, or unregistered aliases. Run
`git check-ignore --no-index` against the six generated files and verify it
leaves `index.html` and `verify.py` visible. Run the README coverage helper,
inspect the staged diff, and require the staged privacy scan before commit.

The disposable rehearsal passed these checks on the same upstream base.
The delivery checkout checks the final report paths and content again.
If rollback is needed, revert the scoped commit and remove its exact local
ignore entries through the same guarded delivery process.

Both reports passed the targeted hash and alias checks. All six generated
outputs match the scoped ignores, and both authored files stay visible.
README coverage and the staged privacy check passed. The inherited size
and installed catalog warnings match the clean upstream baseline.
