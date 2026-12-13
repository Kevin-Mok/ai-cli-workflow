# Lavish prompt handoff runtime checks

This report records compiler-side runtime and navigation failures before launching the Lavish demonstration executor.

## Symptom and impact

The functions.exec handoff byte check raised `ReferenceError: TextEncoder is not defined`. No create_thread call ran because the error preceded it. The subsequent postmortem lookup rejected `--compact`; the installed skill described a flag absent from the tracked helper. The saved prompt remained intact.

## Evidence and lookup

Observed exact tool errors above on 2026-11-06. Read the tracked postmortem skill before remedies. Initial query: `functions exec TextEncoder is not defined`; retrieval failed on the unsupported flag. Next queries use the tracked helper's documented flag-free search. Applicability: functions.exec is an isolated JavaScript runtime, not a browser or Node environment; the handoff is ASCII, so string length equals UTF-8 bytes after asserting ASCII. Installed helper options cannot establish tracked-helper support.

## Root cause and resolution

The isolated JavaScript runtime does not expose TextEncoder. Asserted the handoff contains only ASCII, then used string length; the verified handoff is 291 UTF-8 bytes. Called create_thread once, receiving 01a1b2f2-1cbb-7752-b3dd-dea7cb6b23d8. read_thread observed it active and reading the exact saved prompt.

The default-sandbox terminal opener then found zero source windows. Query `Kitty source windows socket sandbox` returned ext-sandbox-loopback; the scoped host retry was applicable because it exercises only local socket access for the same authorized navigation. The approved opener exited 0 and verified active Kitty window 2 via unix:/tmp/kitty-2863163 for the existing executor. No duplicate task was created.

## Verification and follow-up

Status: verified workaround for compiler byte count and Kitty navigation. Saved prompt read-back matched exactly (4,935 UTF-8 bytes). Executor launch and navigation are verified; the actual HTML demonstration remains in progress and is not certified by these checks. No application or configuration repair is needed.

Learning decision: no new durable finding. The failures were invocation-specific use of an undocumented JavaScript global and an installed-only helper flag; current tool documentation already describes the isolated runtime, and the tracked skill documents flag-free search. Approved local socket access is covered by ext-sandbox-loopback. Retain this reviewed incident as evidence without widening that finding. No installed skills were edited.
