# Kevin Mok

<EMAIL>  |  647-685-2500

Software developer with about two years of internship experience. Built Python tools that resume interrupted work and contributed Kubernetes deployment changes and regression tests to Kogito during a Red Hat internship.

## Selected experience

### Red Hat | May 2020 – Aug 2021
Cloud/Software Engineer Intern

- Wrote Helm templates to deploy Kogito applications on Kubernetes. Added PostgreSQL persistence, Kafka eventing, and Prometheus monitoring to the chart.
- Fixed a ConfigMap parser that split property values containing an equals sign. Added regression tests so values such as `key=a=b` retain the full value.
- Added Kubernetes startup probes for operator-managed Java services so slow-starting containers could finish initializing before liveness checks began.
- Wrote a contributor guide explaining how to set up the Kogito operator locally, debug it, run its tests, and submit changes.

## Selected Python projects

### Codex Session Analytics | Oct 2026
Incremental log processing

- Built a Python reader for append-only session logs. It saves a checkpoint for each file and verifies the boundary before reading new records.
- Added tests comparing a restarted reader with an uninterrupted scan. Covered files rewritten at the same size and ordinary appends that should decode only new records.
- Wrote a JSON parser that extracts usage metadata while skipping prompt and response text.

### Discord Marketplace | Jan 2026
Listing lifecycle and background jobs

- Encoded allowed listing transitions in Python, separate from Discord commands. The rules reject attempts to reopen a sold or expired listing.
- Limited how many expiring listings an asynchronous worker processes at once and refreshed the market board when listings became unavailable.

## Education

### University of Toronto, St. George | 2024
Computer Science Specialist · Graduated with High Distinction · CS GPA 3.84
