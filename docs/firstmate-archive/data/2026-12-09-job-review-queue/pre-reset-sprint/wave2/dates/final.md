Captain, run these from the `wave2/dates` directory. No sudo is needed.

pdftotext -layout ../../../resume-benchmark/baseline.pdf - | awk '/^Red Hat / {print; getline; print}'

**Expected**
```text
Red Hat                                                            May 2020 - Aug 2021
Cloud/Software Engineer Intern <Kubernetes, Go, Java> Open-source contributions
```

git -C /home/kevin/coding/portfolio-site show --format= -U0 1567a89 -- lib/resume-data.ts | tail -2

**Expected**
```text
-  date: 'Jan 2023 — Aug 2024',
+  date: 'Aug 2022 — Aug 2024',
```

awk '/^[123]\. / {gsub(/\*/, "", $2); print $1, $2}' result.md

**Expected**
```text
1. Affirm.
2. Konrad.
3. Wellstar.
```

**Verified.** The portfolio and archived résumé support **Cloud/Software Engineer Intern, May 2020–Aug 2021**. Official PRs confirm Kevin’s engineering contributions during that interval. The portfolio separately records **Technical Support Engineer Intern, Aug 2022–Aug 2024**, but its master résumé explicitly withholds that entry pending confirmation. The evidence does not establish two distinct placements. [Portfolio decision](/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md:21) · [2020 operator PR](https://github.com/apache/incubator-kie-kogito-operator/pull/480/files) · [2021 Helm PR](https://github.com/kiegroup/kogito-helm-charts/pull/3)

**Use.** Retain the engineering entry in all three drafts. **HOLD** the support title, dates, metrics and combined Red Hat tenure. The approximately two years of internship experience is an aggregate across Kevin’s work.

**Implemented.** Saved exact replacement wording for Affirm and Wellstar’s regression-test claims and Konrad’s Java claim. All three drafts remain untouched. [Read the audit and three edits](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/dates/result.md)