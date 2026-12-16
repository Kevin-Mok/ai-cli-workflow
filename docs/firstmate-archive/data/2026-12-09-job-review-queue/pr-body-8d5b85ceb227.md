## Review behavior

Show which job requirements lack approved evidence, then open the verified packet alongside its supporting claims.

## Acceptance

Depends on merged #13. Exact main `a72a7fe5e10955a43bcc3fa2c39be3c45c2ff21d` and head `8d5b85ceb227bd65874879d9f07117ac0559b0be`.

Run `node --test` under Node 22.15 with the documented offline renderer and OpenClaw fixtures. 20/20 passed on the immutable head, zero skipped. Each constituent commit reproduces its regression and preserves its original file-qualified changes. Staged and exact-tree privacy passed.

Charlie owns independent review and merge.
