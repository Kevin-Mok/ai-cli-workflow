---
name: blood-cli
description: Use when adding or changing a Blood CLI entry point, its flags, help text, exit codes or stdout and stderr output. Not for script emoji hierarchy and NO_COLOR rules outside Blood (cli-output).
---

# blood-cli: one entry point, one flag contract

Every rule cites the file it came from under `/home/kevin/coding/blood/`; each
rests on at least two of bsrc, bls, bvid, burst, bssh, blink and burn.

## Read before writing

- `bsrc/app/main.blood`, `bsrc/core/format.blood`
- `bls/app/main.blood`, `bls/app/render.blood`
- `bvid/core/cli.blood`, `bvid/app/main.blood`
- `burst/main.blood`, `burst/output.blood`
- `bssh/cli.blood`, `bssh/main.blood`, `blink/app/cli.blood`
- `burn/core/style.blood`, `bxyt/README.md`
- `official/blood-code/skills/blood/examples/cli/main.blood`

## Contract

Entry: `pub fn main() -> u8` returns the process status (`burst/main.blood`,
`bsrc/app/main.blood`), with `std.sys.Process.ignore_sigpipe()` first inside
(`bsrc/app/main.blood`, `bls/app/main.blood`) so a closed pipe is a short write.

Exit codes: 0 ok, 1 operation failed, 2 usage or parse error, 3 cannot start.
bvid is the only project with 3 and says so in help: `exit status: 0 done; 1
playback failed; 2 bad usage; 3 cannot start` (`bvid/core/cli.blood`); its
not-built paths return 3 (`bvid/app/main.blood`). bssh returns 2 for usage and 1
for a refused request; blink returns 1 for a reported error (`bssh/cli.blood`,
`blink/app/cli.blood`).

`--help` and `--version` answer before any work and exit 0: bsrc raises
`Fault.Help` and `Fault.Version` (`bsrc/app/main.blood`), bls returns early on
a one-argument check (`bls/app/main.blood`). bsrc and bls write help to stdout;
bvid uses `eprintln` (`bvid/app/main.blood`).

Usage errors go to stderr as `<name>: <message>` plus a `try --help` hint:
`bls: invalid option or value, try --help` (`bls/app/main.blood`),
`blink: ${clean(message)}` (`blink/app/cli.blood`).

`--plain` always turns off color, emoji and wide glyphs: bls sets
`o.icons = .None` and `o.one = true` and honors `NO_COLOR`
(`bls/app/main.blood`); bsrc carries `plain: bool` in `TableStyle` and renders
ASCII (`bsrc/core/format.blood`); burst accepts `--plain` anywhere or
`CLI_PLAIN=1` (`burst/main.blood`); burn's `paint(text, style, plain, color)`
suppresses ANSI (`burn/core/style.blood`).

`--json` when the payload is machine-readable, and stdout stays silent
otherwise. burst states `stdout carries exactly the one result line`
(`burst/output.blood`); bxyt keeps only verified paths on stdout and sends
progress, checks and warnings to stderr (`bxyt/README.md`); bsrc sends scan
progress with `eprintln` (`bsrc/app/main.blood`).

Two parsing styles, chosen by flag count. A flat CLI hand-rolls a loop over
`std.os.args()` and returns a bool or a typed error: bls (`parse(Vec<std.bytes.Bytes>, mut Options, mut paths)`),
blink (`options(Vec<str>) -> Options` with `error: str`), bvid
(`parse_args(argv: [str]) -> Args` with `.Bad { message }`). Many flags use
`@derive(cli.Command)` on a struct, `cli.root`, `cli.Command.spec<Cli>`,
`cli.Command.decode<Cli>`, and `cli.help(spec, cli.ROOT_CMD, cli.HelpLevel.Long)`
for one help page (`bsrc/app/main.blood`;
`official/blood-code/skills/blood/examples/cli/main.blood` shows `cli.parse<Greet>`).

Subcommands: a walker with one `pub const USAGE` string returned for every
parse error (`bssh/cli.blood`), or a verb dispatch over `std.os.args()` where an
unknown verb prints `usage()` and exits 2 (`burst/main.blood`). Per-verb usage
strings sit beside the verb and carry a `keys:` line (`burst/shot.blood`, `burst/clip.blood`).

`--` ends flag parsing, and later words are operands
(`bvid/core/cli.blood`, `bls/app/main.blood`).

Glyph sets keep a plain fallback: `Icons { Mixed, None, Emoji, Unicode, Nerd }`
with `.Mixed` using emoji only for signature types (`bls/app/render.blood`).

Status words travel with colour, never colour alone: `status_color(status: str)
-> Option<str>` maps each lane word to a colour and `.None` for an unknown word
(`burn/core/style.blood`).

## Patterns from bsrc, bls and bvid

`bsrc/app/main.blood`:

```blood
/// The single `--help` page, derived from `Cli` and `ABOUT`.
pub fn usage_text() -> str {
    cli.help(command_spec(), cli.ROOT_CMD, cli.HelpLevel.Long)
}
```

`bls/app/main.blood`:

```blood
        if !parse(args, mut o, mut paths) {
            std.sys.Stdio.eprintln("bls: invalid option or value, try --help")
            return 2
        }
        if o.plain { o.icons = .None; o.one = true }
        if o.plain || std.sys.Env.var("NO_COLOR") is .Some(_) { o.color = false }
```

`bvid/core/cli.blood`:

```blood
    // `--help` and `--version` win over any later error, but only before the `--` separator.
    let i: u64 = 0u64
    while i < n {
        let s: str = argv[i]
        if s == "--" { break }
        if s == "--plain" { plain = true }
        if s == "--help" { help = true }
        if s == "--version" { version = true }
        i += 1u64
    }
```

## Do not

- Do not print usage errors to stdout or exit 0 on a bad flag: bls uses
  `eprintln` and returns 2 (`bls/app/main.blood`); bsrc returns 2 from
  `Fault.Usage` (`bsrc/app/main.blood`).
- Do not start work before `--help` and `--version` answer: bls checks both
  one-argument forms first (`bls/app/main.blood`).
- Do not colorize or glyph-ify `--plain`, or ignore `NO_COLOR`: bls forces
  `.None` icons and no color (`bls/app/main.blood`).
- Do not put a result line, JSON or progress on data stdout: burst keeps one
  result line and bxyt keeps only verified paths (`burst/output.blood`,
  `bxyt/README.md`).
- Do not parse a bad number into a default and continue: bvid errors on
  `invalid number for --limit: '...'` and exits 2 (`bvid/core/cli.blood`).
- Do not let a flag swallow `--`: bvid stops flag parsing there
  (`bvid/core/cli.blood`).
- Do not signal status by color alone or ship a glyph set without an ASCII
  member: burn pairs word and colour, bls keeps `.None`
  (`burn/core/style.blood`, `bls/app/render.blood`).

## Check before done

```sh
scripts/lint-skill skills/blood-cli
blood check bsrc/app/main.blood
./bfoo --help; echo $?
./bfoo --plain --limit abc; echo $?
./bfoo --json | jq -e . > /dev/null
```

All exit 0 except the `--limit abc` probe, which exits 2 with a `bfoo: ...` line
on stderr.

## Boundaries

- `blood-app` owns project layout, manifests, batches, `scripts/check` and the
  build; link it for anything outside this file.
- `cli-output` owns the emoji hierarchy, aligned labels, `--plain` and `--json`
  doctrine, `NO_COLOR`, the 120-column limit and progress on stderr for scripts
  in general.
- `tui` owns OpenTUI behaviour, `dark-theme` the Lavish palette, `gh-publish`
  GitHub surfaces, `github-vercel` Vercel deploys, `tailscale-preview` phone
  previews, and `frontend-design` generic web craft.
