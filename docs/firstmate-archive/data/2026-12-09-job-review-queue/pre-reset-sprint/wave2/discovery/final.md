Captain, the three verification commands run from the discovery lane without sudo.

jq -r '.id, .location.name' stream-role.json

**Expected**
```text
8201471003
Remote Canada
```

jq -r '.id, .location.name' edge-role.json

**Expected**
```text
8208526003
Remote Canada
```

jq -r '.id, .location.name' lyft-role.body

**Expected**
```text
8931413002
Toronto, Canada
```

**Verified.** All three roles matched their employer’s public ATS index, individual posting record, and hosted listing. Each is distinct from the three supplied targets. None states a graduation-year gate.

**Use.** Review **Affirm Streaming Infra** first. It explicitly accepts internships, and Kevin’s Python ingestion and recovery work maps directly to the role. **Affirm Edge Traffic** also accepts internships, but edge networking and infrastructure-as-code experience remain unverified. **Lyft Data Engineer** is conditional on two relevant years and three Toronto office days per week. Lyft does not specify whether internships count.

**Implemented.** Saved the ranked roles, exact IDs and URLs, eligibility findings, evidence gaps, and duplicate checks in [result.md](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/discovery/result.md).