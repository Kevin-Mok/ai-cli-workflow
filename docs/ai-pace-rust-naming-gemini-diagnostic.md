# Name a very fast Rust terminal tool

Paste everything below into Gemini (or another web AI) with web search on, and attach the files listed.

## Question

1. What should I rename `ai-pace-rust` to, so the name is catchy and suggests both
   its speed and its purpose: tracking AI coding quota and how fast it is being used?

## Constraints

- It will be the GitHub repo, folder, Rust crate and the command I type every day.
- One lowercase word, ideally 4 to 10 letters. Easy to say, spell and search for.
- The name must suggest two things equally: that the tool is fast, and what it is for
  (quota left, token use, pace or burn rate). One word that means both is best, the
  way a tachometer is about speed and about limits. Reject names that are only fast.
- Do not use "rust", "rs" or "rune" in the name. The tool does not use the Rune UI library.
- Avoid AI company, product and model names, such as Claude, Codex, Gemini or Flash.
- Avoid names already used by a well-known developer tool, a common Linux command or a popular crate.
- Do not write claims the numbers below do not support.

## Current setup

The tool is a terminal dashboard for people who pay for several AI coding
subscriptions. It shows how much quota is left on each, how fast it is being
used, when it resets, and which one to use next. Scripts can ask it the same
question. It is a Rust port of my own Python tool, `ai-pace`.

Measured 2026-12-23, about 20:00 America/Toronto, on a 12-core Linux desktop with
other apps running. Medians of 10 runs after 1 warmup.

| Check | Rust | Python | Speedup |
| --- | --- | --- | --- |
| Full JSON output, warm cache | 51.4 ms | 5.68 s | 110x |
| Text summary for AI agents | 52.4 ms | 5.75 s | 110x |
| One full table, warm cache | 54.6 ms | 5.34 s | 98x |
| Full JSON output, usage cache removed | 55.6 ms | 5.43 s | 98x |

- First live frame: 2.0 ms, but that frame is only a loading message.
- **Caveat:** Python fetches quota on every run, while Rust can use a saved copy up
  to 60 seconds old. The speedup is the real difference in waiting time, not a pure
  language comparison. A run with the fetch removed from both has not been done.

Names already considered. Beat them or defend one: quotabolt, tokentach,
blinkquota, quotablitz, tokenbolt, warpquota, quotajet, pacebolt, burnblitz,
zipquota. On 2026-12-23 none was a crate on crates.io, and GitHub name searches
found no repo with any stars. `redline` is out: the crate name is taken and
thousands of repos match it.

## Files to attach for context

Attachment folder: [/tmp/web-handoff-rust-naming-F88tiZ](file:///tmp/web-handoff-rust-naming-F88tiZ)

1. `01-README.md`: the public README, with what the tool does and its limits.
2. `02-dashboard.png`: the dashboard, drawn from test data.
3. `03-benchmark-results.txt`: the measured results behind the table above.
4. `04-benchmark-script.sh`: how the timings are taken, so the claim can be checked.
5. `05-technical-notes.md`: how the caching makes it fast.
6. `06-Cargo.toml`: the current crate name, description and dependencies.

## What to calculate

- Check the speedups from the raw timings, and say if "100x faster" is fair wording.
- Score each finalist from 1 to 5 on: suggests speed, suggests its purpose, catchy,
  easy to type, easy to search for.
- For each finalist, search the web, GitHub, crates.io, npm, PyPI and Homebrew for
  conflicts. Give the URL and the date you read it. Write "unverified" for anything
  you could not check; do not fill gaps from memory.

## Ask

1. Give 10 new names, not from my list, each with one line on how it shows speed and
   one on how it shows purpose.
2. Show the score table for your best 5, with my best existing name included.
3. Pick one winner and one backup. Say what could go wrong with the winner.
4. For the winner, write a one-line GitHub description under 120 characters that
   uses the benchmark honestly, and a README tagline.

## Falsifier

Which single number would have to be wrong for your pick to stop making sense?
For example, if the speedup fell to 20x once both tools skip the quota fetch,
would you still choose this name?

## Reuse

For a later benchmark, add a new dated table under "Current setup" and keep this
one. If the question changes, start a new file.
