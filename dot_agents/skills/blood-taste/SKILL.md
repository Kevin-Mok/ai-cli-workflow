---
name: blood-taste
description: Use when naming, commenting on, or writing help, README, CHANGELOG or commit text in Kevin's Blood projects, so short b-names, one-sentence comments, measured status and terse help match the house voice. Not for chat voice (caveman).
---

# Blood taste: names, comments, help and status text

One voice runs through every file cited below: a short name, a one-sentence
comment, a number with its machine, date and method, and help that fits one line.
Every rule cites at least two of `bond`, `bitty`, `bls`, `burst`, `brash`, `bar`,
`bsrc` and `bullet` with the file it came from; quote the file, invent nothing.

## Read before writing

- `official/blood-code/docs/style.md` and its `## Naming` twin in `official/blood-code/skills/blood/SKILL.md`; `official/blood-code/apps/README.md` for the `b`-prefixed reference apps.
- `bls/README.md`, `brash/README.md`, `burst/README.md`, `bsrc/README.md`, `bitty/README.md`; `bitty/app/layout_tests.blood`, `bond/core/nav_tests.blood`.
- `bond/AGENTS.md`, `bmux/AGENTS.md`, `bouncer/AGENTS.md`; `bullet/CHANGELOG.md`, `bar/CHANGELOG.md`, `bar/docs/benchmarks.md`; `bls/app/main.blood`, `burst/main.blood`.
- `/home/kevin/linux-config/references/system-design.md`, `/home/kevin/.agents/skills/blood-app/SKILL.md`, `/home/kevin/.agents/skills/caveman/SKILL.md`.

## Contract

Projects. One short lowercase word starting with `b`, no dash: `bls`, `bsrc`,
`bitty`, `brash`, `bar`, `bond`. Upstream reference apps keep that shape: `bcsv`,
`bdu`, `bfd` in `official/blood-code/apps/README.md`. Inside a project,
`official/blood-code/docs/style.md` governs: `snake_case` files and functions,
`UpperCamel` types, `SCREAMING_SNAKE_CASE` constants, `Error` or `Owner.Error` or
`FooError`, `Options` and `Config`, never `Opts`, `Cfg` or `Ctx`.

Comments. `///` carries only the contract the signature cannot show, in one
sentence, with no restatement of the parameters. `bond/core/nav_tests.blood` opens
a helper with that sentence, then its signature. The style doc sets the scope:
"write `///` only for contracts the signature omits (invariant, unit, range,
ownership, ordering)".

Tests. Titles are sentences and each `assert` carries one fact:
`test "half split rounds nearest and keeps both pieces"` in
`bitty/app/layout_tests.blood`; `test "go_lists_folder_and_selects_the_first_item"`
in `bond/core/nav_tests.blood`.

README. The opening names the project, the job, and Blood where the project
rewrites or competes with a named tool, then that tool and one honest proof or
gap. `brash/README.md`: "Brash is a fish-compatible interactive shell written in
Blood". `burst/README.md`: "Fast X11 region capture for Linux, written in Blood",
against `scrot`/`maim`/`slop`. `bls/README.md` keeps plain `ls` as the default.
`bitty/README.md`: "benchmarked against Kitty's startup". `bsrc/README.md` opens
with the job alone. Section order is `blood-app`'s.

Status. What works, then the gaps. `bitty/README.md` writes "One honest gap
remains:" and says the release gate has only run on private Xvfb displays until
the owner's desktop runs it.

Numbers. Machine, date and method travel with every figure.
`bar/docs/benchmarks.md`: "AMD Ryzen 5 5500, Ubuntu 24.04, i3 4.23, 135 DPI,
2026-12-27. Each pair samples the legacy stack and then Blood for 300 seconds
each after separate 30-second warmups". `bsrc/README.md` states the input and the
agreement: "On **1,052 valid JSON files** from VS Code, both counters agreed on
every file and every count".

Help. Usage is terse and goes to stderr on a mistake. `burst/main.blood` prints
`usage: burst <shot|clip> [options]` plus a `keys:` line per verb.
`bls/app/main.blood` prints its usage line and then
`bls: invalid option or value, try --help`. `/home/kevin/linux-config/references/system-design.md`
says "Cut taglines, helper text and secondary labels. If a screen needs them to
make sense, fix the layout."

Changelog. One heading per version, verb-first lines, one change each;
`bullet/CHANGELOG.md` pins and refreshes, `bar/CHANGELOG.md` pins alone. Prior
entries stay.

Commits. Conventional and concrete: `bond/` logs
`fix(app): fill the row on a wide window and hide the slider ruler`; `bar/` logs
`chore: migrate bar to Blood 0.0.26`.

Project rules. One fact per imperative bullet, no narrative: `bond/AGENTS.md`
lists the done command and its exact `PASS` line; `bouncer/AGENTS.md` what must
never be logged.

Files. Everything written to disk is plain prose, comments and commits included.
`/home/kevin/.agents/skills/caveman/SKILL.md` stops its voice at "Anything
persisted outside chat: code, comments, commits, docs, ...".

## Patterns from bitty, bond, bullet, bar

`bitty/README.md`:

```text
# Bitty

**A transparent, spiral-tiled terminal written in Blood, benchmarked against Kitty's startup.**
```

`bond/core/nav_tests.blood`:

```text
/// Writes a file of `bytes` zero bytes under `root`.
priv fn nav_file(root: str, name: str, bytes: u64) needs { std.sys.Fs } fails { std.sys.IoError } {
```

`bullet/CHANGELOG.md`:

```text
## Blood 0.0.26

- Pin the bullet compiler to Blood 0.0.26 and refresh the locked Blood packages.
```

## Do not

- Do not invent a number, quote or claim, and do not bury the one you lack. `bitty/README.md` names the missing measurement on its own line and keeps the target open.
- Do not open with a tagline or marketing adjective. `bar/README.md` opens with what it is and the live measurement.
- Do not restate the signature in `///`. `bond/core/nav_tests.blood` states what the helper writes.
- Do not write `Opts`, `Cfg`, `Ctx` or a `*Err` type. `official/blood-code/docs/style.md` shows `Options`, `Config` and `Owner.Error`.
- Do not pack several rules into one bullet. `bmux/AGENTS.md` and `bouncer/AGENTS.md` give each rule its own line with its reason.
- Do not use the caveman voice in a file, commit or changelog. `bitty/README.md` and `bullet/CHANGELOG.md` are plain sentences.

## Check before done

```bash
scripts/check FILE MIN                  # prints the PASS line (bond/AGENTS.md)
env -u DISPLAY blood lint               # bitty/README.md checks block
grep -rn "Opts\|Cfg\|Ctx" core app      # style doc naming, zero hits
git -C /home/kevin/coding/blood/bond log --oneline -5
git -C /home/kevin/coding/blood/bar log --oneline -5
```

Rerun the command behind every README number and paste its output beside the
figure; a claim with no recorded result is a gap.

## Boundaries

- `blood-app` owns layout, manifests, README section order, done commands and the project `AGENTS.md` shape; this skill owns the words inside them.
- `cli-output` owns emoji, glyph sets, `--plain`, `--json` and column width; `gh-publish` owns GitHub surfaces, social previews and release notes; `github-vercel` owns deploys and `tailscale-preview` the phone preview.
- `tui` owns OpenTUI, `frontend-design` generic craft, `dark-theme` the Lavish palette, and `caveman` the chat voice that never reaches a file.
