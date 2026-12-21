---
name: vocab-suggestions
description: Use before a plan, design direction or prompt is confirmed, or when asked for `vocab-suggestions`, lingo, terminology or jargon: name the 3 specialist terms that would sharpen it, with example usage and a rewritten prompt for it.
---

# Vocabulary Suggestions

You can only ask for what you can name. When a request is vague, the gap is
usually a missing word, not missing effort: the user says "make it feel
premium", "make the plan tighter", "make this safer", and the plan guesses.
The fix is to hand back the exact term a practitioner would use, plus the
sentence they would have written with it. Vocabulary is capability.

## When this runs

- Plan mode about to hand a plan over for approval: put the block after the
  plan summary and before the approve question. Never replace or hide the plan.
- Before confirming any direction the user will judge: a design, a prompt for
  another model, an architecture, a scope call.
- On `vocab-suggestions`, "give me the words", "what is this called", "better
  terminology", or a request to sharpen a prompt's language.

Do not ask permission first and do not stall the plan waiting on a reply. The
block is short, additive and skippable.

## Output: exactly three terms

Three, ranked by leverage. Three is the limit because a longer list stops being
actionable: the user reads it, likes it, and changes nothing. Pick the terms
whose absence is currently costing the user a decision.

For each term, four lines in this shape:

```
**<term>** — <meaning in one sentence, in the user's own domain>
Usage: <one sentence a practitioner would actually say>
Your prompt: <the user's original request rewritten using this term>
```

- **Term** is the field's real word: `idempotency`, `blast radius`,
  `admission gate`, `idempotent retry`, `decision-complete plan`, `design
  tokens`, `regression surface`, `acceptance criteria`, `latency budget`,
  `reversibility`, `single source of truth`, `time to first value`. Not
  "robust", "scalable", "best practice", "AI-powered", "seamless".
- **Usage** proves the word is real and usable. One sentence, imperative, in
  the register the user would speak. If you cannot write a natural sentence
  with it, the term is wrong: pick another.
- **Your prompt** rewrites their request with that one term doing the work.
  Per term, never one combined rewrite: the point is seeing what each single
  word changes, and a merged version hides that.
- Finally, one line: which term to adopt first and why, in a clause. This is
  the recommendation, not a fourth term.

## Choosing the three

- Read the field the work actually lives in: database, security, hiring,
  writing, frontend, finance. Borrow that field's vocabulary, not software's,
  when the work is not software.
- Prefer the term that converts a feeling into a checkable property. "Make the
  plan tighter" becomes `decision-complete`; "make it safer" becomes
  `blast radius` or `reversibility`; "make it faster" becomes `latency budget`.
- Pick words whose absence is visible in the current plan: a plan with no
  rollback step is asking for `reversibility`; a plan with no numeric target is
  asking for `acceptance criteria`.
- Skip anything the user already said in other words. Saying `idempotency` back
  to someone who wrote "retrying must not double-charge" teaches nothing; pick
  the next candidate instead.
- If the user is dissatisfied with the current direction, name the term that
  names the dissatisfaction. "It looks generic" is usually `design tokens` or
  `visual hierarchy`, not "more polish".

## What not to do

- No dictionary definitions, no etymology, no "fun fact". Meaning in one line.
- No thin synonyms of words already present. Three near-duplicates are one
  term padded to three.
- No flattery, no preamble ("Great question!"), no apology for the terms.
- Do not rewrite the plan itself here. This block teaches vocabulary; the user
  or a later turn applies it.
- Do not invent terms to sound technical. A wrong term costs more than a plain
  one, because the user will use it in front of other people.

## Examples

User: "the dashboard feels cheap, make it look expensive"

- **visual hierarchy** — the order the eye is forced through, decided by size,
  weight and space.
  Usage: "Give the total one visual hierarchy: it is the biggest thing on the
  page, the sparkline is support."
  Your prompt: "Rebuild the dashboard around a single visual hierarchy so the
  first number dominates and every other element sits below it."
- **design tokens** — named values for color, spacing, radius and type that
  every component reads instead of hard-coded values.
  Usage: "Move the greys into design tokens so there is one ramp, not nine."
  Your prompt: "Replace the hard-coded greys and paddings with design tokens so
  the dashboard reads as one system instead of nine components."
- **optical weight** — the perceived heaviness of an element, which differs from
  its CSS size.
  Usage: "The card border and the shadow both carry optical weight; drop one."
  Your prompt: "Fix the optical weight balance: one dominant total, quiet card
  chrome, no competing shadows."

Adopt `visual hierarchy` first: it decides the layout, and the other two only
polish what it places.

User: "make the plan shorter"

- **acceptance criteria** — the observable result that proves the work is done.
  Usage: "Write acceptance criteria as commands with expected output, not
  adjectives."
  Your prompt: "Cut the plan to the acceptance criteria each step must satisfy,
  and delete any step that proves nothing."
- **decision-complete** — a plan a cheaper worker can execute without asking a
  question.
  Usage: "This card is not decision-complete; it leaves the retry policy open."
  Your prompt: "Rewrite the plan so every card is decision-complete: exact
  files, exact signatures, one done-check."
- **reversibility** — how cheaply the change can be undone, which decides how
  much review it needs.
  Usage: "Flag reversibility per step; the migration is one-way, so it needs a
  backup first."
  Your prompt: "Annotate each step with its reversibility and keep the one-way
  steps behind an explicit approval."

Adopt `decision-complete` first: it is the property the plan is failing, and
the other two attach to its cards.