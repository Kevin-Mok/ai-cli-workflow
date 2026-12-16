# Affirm · Software Engineer I, Backend

**Technical fit warrants manual review. Personal eligibility is conditional.** The strongest matches are Kevin’s Python ingestion work and his Red Hat internship contribution to the Kogito Helm chart. The largest technical gap is evidence that he launched a backend at production scale. Affirm lists Ontario as eligible, but Kevin’s current province and sponsorship needs remain unconfirmed in the reviewed evidence.

**Identity.** Greenhouse posting **8222698003**, Affirm requisition **P-BE-L4-NA-27**, Remote Canada. The employer lists an existing vacancy with a CAD 101,000–151,000 annual base range and assigns teams after interviews. The former Canadian Continuous Delivery posting **8181185003** returned HTTP 404. The requirements below come exclusively from the assigned posting. [Official posting](https://job-boards.greenhouse.io/affirm/jobs/8222698003) · [Saved identity and status checks](proof/posting-check.json)

## Eligibility

| Condition | Finding for Kevin |
|---|---|
| Residence | The role accepts residents of AB, BC, MB, NB, NL, NS, ON, PE, or SK. A Toronto resident meets the geographic rule. Kevin’s university, phone, and time zone do not establish current residence. |
| Canadian work authorization | The form asks about present or future sponsorship. The reviewed posting gives no sponsorship decision. Current authorization and sponsorship needs require Kevin’s confirmation. |
| Experience and level | Engineer I. Affirm explicitly counts internships and gives no numeric experience minimum. Kevin reports approximately two years of internships overall. The dated Red Hat engineering internship is May 2020–Aug 2021. No full-time or post-graduation years are credited. The scale aspect of the qualification is assessed below. |
| Graduation | Kevin completed U of T Computer Science in 2024. The posting specifies no graduation cohort, enrollment requirement, or degree deadline. |

## Requirement-to-evidence scorecard

**Direct** means the reviewed work demonstrates the listed skill. **Partial** means it supports a named part of the requirement. **Unverified** means the reviewed sources do not establish it. These ratings assess evidence coverage, not the likelihood of an offer.

| What Affirm seeks | Rating | Evidence and limit |
|---|---|---|
| Backend development using Python or Kotlin | **Direct — Python** | The session-log reader checkpoints each file and reads appended JSONL records. The marketplace worker runs listing expiry with bounded concurrency. These are two distinct Python implementations. [Project evidence](proof/project-evidence.json) |
| Work or internship developing and launching backends at scale | **Partial** | The Red Hat internship supplies professional Kubernetes deployment work. Neither that contribution nor the Python projects establishes traffic volume, a production-scale launch, or Kevin’s ownership of one. [Red Hat source](#red-hat-and-education) |
| Distributed-system components and infrastructure | **Partial** | Kogito Helm changes integrate PostgreSQL persistence, Kafka eventing, and Prometheus monitoring on Kubernetes. Other portfolio material documents a limited Terraform/EC2 practice exercise. MySQL experience is unverified. [Red Hat and practice sources](#red-hat-and-education) |
| Turn a scenario into a tested solution spanning components | **Direct** | The analytics reader combines log parsing, persisted checkpoints, and usage accounting. One regression compares bounded restart-based processing with an uninterrupted scan. Another checks rewritten content with an unchanged file-size signature. All 16 ingestion tests passed from the cited revision. [Test run](proof/python-tests.txt) |
| Navigate an existing codebase, debug others’ code, and review changes | **Partial** | Kevin corrected ConfigMap parsing in the existing Kogito operator and added regression tests for values containing equals signs. There is no direct example here of written review feedback to another engineer. [Red Hat source](#red-hat-and-education) |
| Grow through feedback from peers, managers, and stakeholders | **Unverified** | The reviewed material gives no specific example of Kevin seeking feedback and revising a design in response. |
| Communicate and collaborate across a global team | **Partial** | Kevin’s Kogito onboarding guide explains setup, debugging, tests, and contribution steps to other developers. That demonstrates written communication. Verbal and cross-time-zone collaboration are unverified. [Red Hat source](#red-hat-and-education) |
| Contribute to team goals and communicate risks or trade-offs | **Partial** | The chart contributions and guide are concrete work in a shared project. The reviewed evidence gives no particular stakeholder discussion or trade-off decision. |
| Balance delivery speed and quality while protecting availability | **Partial** | Startup probes let Java services initialize before liveness checks begin. The ConfigMap regression test protects a known failure case. Neither establishes downtime reduction or release speed. |
| Track service health, escalate, and participate in on-call work | **Partial** | Kevin added Prometheus support to the chart. Personal responsibility for alerts, production metrics, incident escalation, or an on-call rotation is unverified. |
| Support team development | **Direct — written contribution** | The onboarding guide gives other contributors a path from local setup to debugging and testing. [Red Hat source](#red-hat-and-education) |

## Red Hat and education

The local portfolio records the internship title, dates, chart changes, startup probes, ConfigMap regression test, and contributor guide in the Red Hat engineering entry. The local contribution record identifies Kogito Helm PRs #1–4, operator parser fix #874, startup probes #826, and contributor guide #875. These are local source checks without fresh execution of the Red Hat tests. [Engineering entry](/home/kevin/coding/portfolio-site/lib/resume-data.ts:343) · [Chart contribution record](/home/kevin/coding/red-hat-contributions/RED-HAT-CONTRIBUTIONS.md:101) · [Operator contribution record](/home/kevin/coding/red-hat-contributions/RED-HAT-CONTRIBUTIONS.md:73)

Kevin confirmed the 2024 graduation year and approximate total internship experience. The engineering education record gives the Computer Science Specialist program at St. George, High Distinction, and 3.84 CS GPA. EC2 evidence is limited to personal infrastructure practice. [Education](/home/kevin/coding/portfolio-site/lib/resume-data.ts:111) · [Internship guidance](../../morning/review-guidance.md) · [EC2 practice](/home/kevin/coding/portfolio-site/lib/resume-master-all-variants.md:2853)

**Manual review decision.** Confirm current province and whether Kevin needs Canadian sponsorship now or later. A concrete example of a backend launch with a documented workload would resolve the biggest technical gap.
