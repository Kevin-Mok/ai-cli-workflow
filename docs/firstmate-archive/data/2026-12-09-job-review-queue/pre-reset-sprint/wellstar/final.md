Captain, from the `wellstar` working directory, no sudo is needed.

pdfinfo resume.pdf | awk '/^Pages:/ {print $2}'

**Expected**
```text
1
```

jq -r '[.title, .jobLocationType, .applicantLocationRequirements.name] | join(" | ")' proof/posting.json

**Expected**
```text
Junior Software Developer | TELECOMMUTE | CA
```

head -n 1 result.md

**Expected**
```text
# WELLSTAR PatientSERV · Keep for manual review
```

**Verified.** WELLSTAR accepts internship experience and offers fully remote work anywhere in Canada with Eastern Time overlap. Kevin’s TypeScript, Python and SQLite work supports a technical fit. Direct C#/.NET and SQL Server experience remains unverified. The posting accepts either Python or TypeScript and lists SQL Server as an asset. [Official posting](https://wellhealthtechnologiescorp.applytojob.com/apply/URnVV0S4yQ/Junior-Software-Developer)

**Use.** Confirm Kevin’s current work location, Eastern Time availability and ongoing Canadian work eligibility before proceeding. The role remains a manual seed with zero discoveries.

**Implemented.** Saved the private [one-page résumé](./resume.pdf), [requirement-to-evidence scorecard](./scorecard.md) and [result with proof](./result.md). The résumé identifies the 2024 U of T education and two years of internship experience. No application was submitted.