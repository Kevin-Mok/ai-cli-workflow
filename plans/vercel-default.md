# Default Vercel delivery

Use an existing, specified Vercel target for deployment by default. Keep GitHub integration and the Brightwick URL intact.

- [x] Compare the existing rules and record approval for the added scope.
- [x] Reproduce the missing instruction in the router test and refresh the live instructions.
- [x] Compare admission, routing, size and inventory checks against baseline.

The live Codex symlink reflects the rule. Scoped refresh updated the managed audit reference. Revert this change to restore the previous default. The rule leaves unspecified targets alone.

The focused router test passed. Routing stayed at 75/83. Existing failures remain for stale gh-publish costs, 28 inventory gaps and instruction budgets. Both instruction paths together added 212 loaded bytes.
