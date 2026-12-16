# Host review of the scale eligibility patch

Review the three-file patch on `b04e0daed0fba69dd05021b5fb60170eff8d75be`. The only runtime change holds a forwarded posting when its required or experience section explicitly requires work at scale and the duration check alone would otherwise pass. Existing exclusions still take precedence. Preferred scale experience stays optional.

- Patch [qualification.patch](qualification.patch), SHA-256 `9acc1d4bc30788189213bedb4333ec43a677a173ab5c0d9b308dfe8928a2e401`.
- Scope `src/forwarded_review.py`, corresponding synthetic test rows in `test/forwarded-intake.test.mjs`, and `plans/forwarded-alert-pilot.md`. Keep the plan with the code and tests.
- Review found six added lines, no unrelated tracked or untracked changes, no private paths, résumé or alert content, credentials or employer identifiers. The code adds no I/O, calls, launches, publishing behavior or data writes. The existing report may now display HOLD for this explicit qualifier.
- The worker left the diff unstaged and made no commit or push.

## Offline replay from the job checkout

```sh
git diff --check
git apply --reverse --check ../matcher-audit/qualification.patch
python3 -B ../matcher-audit/qualification-probe.py
node --test --experimental-test-isolation=none test/review-queue.test.mjs
env -u OPENCLAW_FIXTURE_ROOT -u PORTFOLIO_ROOT TMPDIR="$(realpath ../matcher-audit/delivery-replay/tmp)" PYTHONDONTWRITEBYTECODE=1 node --test --experimental-test-isolation=none
```

The direct resolver passed 9/9 with byte-identical output to the prior green receipt. The queue unit subset passed 6/6. Full offline replay had 10 passes, 11 failures and two fixture skips. Nine failures reported child-process EPERM and two were secondary CLI assertions. Rerun the forwarded-intake integration tests on the approved host before delivery. The held-out outcomes remained unchanged. The patch does not establish evidence of scale or assess equivalent wording outside the explicit phrase.

- [Direct resolver output](delivery-replay/qualification.json) · [Queue unit output](delivery-replay/queue-tests.txt) · [Full offline output](delivery-replay/full-tests.txt)
