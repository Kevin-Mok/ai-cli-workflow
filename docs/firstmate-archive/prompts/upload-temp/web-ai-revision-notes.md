# Revision notes for the web AI (PheedLoop résumé, 2026-12-13)

Read this, then answer the questions at the end. Only redacted material is included.

## Round 1 (revision 12), reviewed by Neon

- Score: 4/10. Verdict: changes needed.
- Reviewer: `fm-plan-review --mode neon` (Gemini), read-only, given the posting text and the redacted page PNG.
- Findings (8):
  1. Every bullet uses an "about XX%" figure that looks invented. The Zod-validation bullet claims "about 90%" blocked, which is illogical. Rewrite with concrete facts or measured numbers.
  2. Django proof is from 2018. Bullets are out of order. Put current work first or move the project lower.
  3. Headline says REST APIs, but no bullet shows endpoint design, auth or error handling. No testing, CI or monitoring evidence.
  4. Five bullets start with "Built" and most use "cutting ... by about XX%". Vary verbs; state scope.
  5. A personal blog is split across two project blocks. Merge the Docker/Nginx deployment into it.
  6. Education is at the bottom and 2024 to Jan 2026 has an unexplained gap.
  7. Dates are inconsistent: right-aligned in Experience and Education, in parentheses in Projects. Projects are not newest-first.
  8. Skills line is crowded, omits tools that appear in projects, and lists Git and SQL without proof.

## Owner rule added to the review rubric

- Owner-confirmed numbers stay. The reviewer must not ask to remove one.
- Unclear scope gets a `[NEEDS SCOPE]` flag plus a suggested qualifier (sample size, timeframe, baseline). The number itself is challenged only if it is 0% or 100%, hypothetical, or implies scale inconsistent with 2 to 3 years of experience.
- Firstmate posted a note on the PR saying confirmed numbers stay and must be checked against the bank before any is dropped.

## Round 2 (revision 13): in progress

- Worker: OpenCode Go `opencode-go/glm-5.3`, effort `low`. Task: address the 8 findings, keep confirmed numbers, add qualifiers only where the bank supports them, re-render one page, pass layout checks, run the redaction check (no name or contact text in the PNG).
- Status: worker relaunched and running. No output yet.
- Next: review the PDF and PNG, run Neon round 2 (last allowed round), post the review on PR #26, then Kevin decides.

## Constraints for any answer

- Do not invent metrics, employers, dates or claims.
- Do not ask to delete owner-confirmed numbers.
- Output: a numbered list of fixes, each with the bank line that supports it or a note that none does.

## Questions

1. Which of the 8 findings need the candidate's input rather than a rewrite?
2. Which of the "about XX%" bullets can keep a confirmed number with a scope qualifier, and what qualifier fits the bank?
3. Is a one-page layout with the education move and project reorder achievable without cutting a paid example?
