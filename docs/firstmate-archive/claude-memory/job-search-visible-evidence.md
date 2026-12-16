---
name: job-search-visible-evidence
description: Job-search résumé work must show visible proof of feedback and improvement on the job PR at every step
metadata:
  node_type: memory
  type: feedback
  originSessionId: aac0c899-1594-43c3-8dd7-f384615dd1f4
  modified: 2026-12-12T21:10:27.374Z
---

For job-search résumé revisions, every step (plan, render, review, fix) must leave visible evidence on the job's GitHub PR: a clean redacted preview (no markup) of each version the feedback is about, redacted numbered marked-up PNG previews, the feedback scorecard, and a before/after summary. Local files or chat summaries alone do not count.

**Why:** 2026-12-12 Kevin asked where the proof was on PR 23 after a demo that ran only in /tmp; he is testing the new non-OpenAI pipeline and needs proof he can see.

**How to apply:** After each revision step, post a commit-scoped COMMENT review per `/home/kevin/coding/job-search-discord-mvp/.local/resumes/PR-PREVIEW-WORKFLOW.md` (redact name/contact, check with OCR, upload through GitHub's web UI). The standalone clean-preview PR comment shows only the final version after all fixes; earlier clean versions go only in the review. Never put original PDFs, unredacted images or local paths on GitHub. Canonical log: linux-config feedback.log entry 2026-12-12.
