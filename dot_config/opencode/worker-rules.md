# Worker execution rules

1. Batch independent `read`/`glob`/`grep`/`bash` calls into one turn.
2. Keep new test files. Leave passing regression tests in the repo.
3. Validate against the repo's real test suites and fixtures, never mock inputs you invented to pass.
4. After 3 failed edit-test cycles, stop, summarize in at most 8 lines, and escalate.
