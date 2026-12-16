Captain, run these three offline checks from the integration lane. No sudo is needed.

python3 -B source_adapter.py --plain retired

**Expected**
```text
RETIRED | closed | hold | Employer snapshot is closed or its open status is unknown.
```

python3 -B source_adapter.py --plain generic

**Expected**
```text
HOLD | unknown | hold | Employer snapshot is closed or its open status is unknown.
```

python3 -B source_adapter.py --plain live

**Expected**
```text
OPEN | open | hold | Employer capture is missing a description, responsibilities or hard requirements.
```

**Verified.** All 12 adapter tests and 12 wave-one replay tests passed. The landed intake CLI moved the same synthetic alert from `manual_review` to `hold` when generic-board evidence replaced the exact Canadian posting evidence. The live command uses an empty description to show that canonical proof clears the source-status check and reaches the next gate.

**Use.** The smallest integration seam is the existing `--sources` input. Its producer can derive `open`, `closed`, or `unknown` from evidence bound to the requested posting URL and capture time. The verdict establishes status at capture time only.

**Implemented.** Saved the [result and reproduction instructions](./result.md), [offline adapter](./source_adapter.py), and [regression tests](./test_source_adapter.py) in this lane. The verified checkout stayed clean at `465a4ff`.