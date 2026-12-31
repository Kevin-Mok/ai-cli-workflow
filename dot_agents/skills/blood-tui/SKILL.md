---
name: blood-tui
description: Use when building or changing a Blood terminal UI that draws a full-screen frame. Not for one-shot script output (cli-output) or TypeScript and Rust TUIs (tui).
---

# blood-tui: frame-drawing terminal apps in Blood

Covers the vendored `pkg/tui` stack, the keyboard and state contract, and the
scriptable path. Every rule cites at least two projects.

## Read before writing

- `banger/workspace.blood`, `bmux/workspace.blood` — members and per-package comments.
- `banger/app/tui/view.blood`, `banger/app/tui/cli.blood`, `banger/app/tui/main.blood`.
- `banger/pkg/tui/INTERFACE.md` — the `tui`, `tui.kit`, `tui.engine` contract.
- `bitty/app/render.blood`, `bitty/app/theme.blood`, `bitty/app/tabs.blood`, `bitty/vendor/ui.tokens/README.md`.
- `bmux/core/config.blood`, `bmux/AGENTS.md`, `bmux/plans/bmux.md` section 6.3.
- `bps/src/classic.blood`, `bps/README.md`, `behold/README.md`, `boutme/docs/catalog.md`, `boutme/web/explorer.js`, `bar/app/layout.blood`.
- `skills/blood-ux/references/tokens.md` — the [token table](../blood-ux/references/tokens.md); read it before picking a colour.
- `references/keys-and-states.md` in this skill — read it when listing keys, drawing a status line or designing a state.

## Contract

- Vendor the stack as workspace members: `pkg/tui`,
  `pkg/ansi`, `pkg/terminal`, `pkg/fuzzy`, `pkg/ui/tokens`
  (`banger/workspace.blood`). Each member carries a comment saying what it is
  and that it is pinned and never edited (`bmux/workspace.blood`).
  `scripts/vendor` writes a git-ignored `pkg/`, so a card never edits or
  commits it (`bmux/AGENTS.md`).
- The host is opened once and closed on every exit path, including a child
  request (`banger/app/tui/main.blood`). Without a terminal, exit with one
  line or print the data path (`banger/app/tui/cli.blood`).
- Keys: arrows and `j`/`k` move, `/` filters, `?` help, Tab moves between
  panes, Enter opens, Esc goes back, `q` quits. Never make an F-key the only
  route to a daily action (`bps/README.md`). Typing wins: while text has focus,
  printable keys edit it and shortcuts stay off (`banger/app/tui/app.blood`,
  `app_console_key`).
- The footer lists the keys that work now and changes with the mode. bps
  swaps its key line for `dash_footer(s)` while a prompt, a message or a
  pending prefix is live (`bps/src/classic.blood`); banger shows a hint only
  while a key prefix is pending (`banger/app/tui/app.blood`, `app_hints`).
- Key names canonicalise modifiers as `C-`, `M-`, `S-` whatever spelling
  arrived, and a one-byte letter keeps its case
  (`bmux/core/config.blood`, `normalize_key_name`).
- Focus is visible without colour: reverse video, a border or a marker
  (`banger/app/tui/view.blood` draws the console cursor in `ansi(0)` on
  `ansi(7)`; `bitty/app/render.blood` paints a focused frame). Pair every
  state colour with a word.
- Status line: emoji-led label, gap, value, blocks joined by `│`
  (`bar/app/layout.blood`), or a one-row tab strip with the focused slot in
  the cursor colour and black text (`bitty/app/render.blood`).
- Every view designs five states: loading, empty, no match, error naming the
  next step, and terminal too small (`banger/app/tui/view.blood` prints
  `"too small"`, then `"loading"` or `"empty"`, and a column error in
  `ansi(1)`; `boutme/web/explorer.js` renders `"No matching projects."`).
- Selection tracks an identity, not a row number. Tabs keep ids that are
  never reused and are matched to panes by id (`bitty/app/tabs.blood`).
- Scriptable: the same data leaves through `--json` and `--plain`. banger's
  `--list --json` is one single-line array, `--check-config --json` one object,
  and `--json` alone is a usage error
  (`banger/app/tui/cli.blood`, `banger/app/tui/main.blood`).
- Colour goes through `Ink` and `Tone` at three depths — rgb, c256, c16 —
  never a raw rgb in an app (`bitty/vendor/ui.tokens/theme.blood`,
  `bitty/app/theme.blood`). Values come from the blood-ux tokens.

## Patterns from bmux, banger, bps

A vendored stack, each member explained (`bmux/workspace.blood`):

```blood
    // `pkg/ansi` the control-sequence scanner, `pkg/terminal` the terminal host and
    // frame encoder, `pkg/ui/tokens` the shared cell-lane tokens, and `pkg/verify` the model
```

The states, in the column renderer (`banger/app/tui/view.blood`):

```blood
            let len = col.entries.len()
            if len == 0u64 {
                if !col.loaded {
                    v.text_untrusted("loading", foreground: tui.Color.ansi(8))
                } else {
                    v.text_untrusted("empty", foreground: tui.Color.ansi(8))
                }
                return
            }
```

The footer that names live keys (`bps/src/classic.blood`):

```blood
    let footer = if s.prompt.is_empty() && s.message.is_empty() && s.pending.is_none() {
        " m Menu   / Filter   Enter Details   t Terminate   $kill Kill   v View   ? Help   q Quit"
    } else { dash_footer(s) }
```

## Do not

- Do not open a frame without a terminal. banger closes the host and exits 2
  with `"banger: needs a terminal on standard input and output"`
  (`banger/app/tui/main.blood`); behold prints a range instead, with `-pp`
  and `--max-bytes` (`behold/README.md`).
- Do not let colour alone carry focus or status; bitty keeps a focus frame
  beside its red outline (`bitty/app/render.blood`, `bitty/app/theme.blood`).
- Do not invent a second config or key vocabulary. banger reads the ranger
  `rc.conf` and reports lines it cannot run (`banger/README.md`); bmux canonicalises
  key names instead of adding spellings (`bmux/core/config.blood`).
- Do not print from inside the frame; banger writes only after the host
  closes (`banger/app/tui/main.blood`).

## Check before done

- `scripts/vendor` then `blood check core app/tui app/gui` (`banger/README.md`).
- `scripts/check FILE MIN` prints exactly `PASS FILE N tests` (`bmux/AGENTS.md`).
- `scripts/build --check` for a one-binary terminal app; bitty runs `scripts/check --plain --json` across both profiles (`bitty/README.md`).
- bps runs `scripts/check` and asserts `--version` prints the pinned line (`bps/README.md`).
- `banger --list --json` and `banger --check-config --json` prove the scriptable path (`banger/app/tui/cli.blood`).
- Drive the real app in a fake terminal, capture the pane, then resize, per `/home/kevin/.agents/skills/tui/SKILL.md`.

## Boundaries

- `blood-app` owns layout, manifests, batch splits, `scripts/check`, `scripts/vendor` and FFI shape.
- `cli-output` owns emoji hierarchy, aligned labels, `--plain`, `--json`, `NO_COLOR` and progress on stderr for scripts that exit.
- `tui` owns OpenTUI (TypeScript, React, Solid, Rust) and its traps; this skill is Blood only.
- `blood-ux` owns the identity and the [token table](../blood-ux/references/tokens.md); `dark-theme` owns Lavish, `frontend-design` generic craft.
- `blood-gui` owns native windows, `pkg/ui` patches and README screenshots.
