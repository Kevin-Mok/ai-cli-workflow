# Keys, status line and states

Companion to `SKILL.md`. Read it when you list keys in a footer, draw a status
line, or design a state. Every row cites the project it came from.

## Keys

| Key | Action | Project |
|---|---|---|
| arrows, `j`/`k` | move through rows | `boutme/docs/catalog.md` ("Arrow keys move through matches") |
| `/` | filter or search | `bps/src/classic.blood` footer, `boutme/docs/catalog.md` ("press / to search") |
| `?` | help for the current view | `bps/README.md`, `bps/src/classic.blood` |
| Tab | move between panes, tabs or fields | `bps/README.md` ("Use Tab to switch categories") |
| Enter | open, expand or activate | `bps/README.md` ("Use Enter to expand a group") |
| Esc | clear the query, or go back | `boutme/docs/catalog.md` ("Escape clears a query or returns from a detail") |
| `q` | quit | `bps/README.md`, `behold/README.md` ("press n for the next match, N to go back and q to quit") |
| `y` | confirm an action | `bps/README.md` ("Confirm actions with y") |
| `Ctrl-R` | reload | `bps/README.md` |
| `C-`, `M-`, `S-` | canonical modifier prefixes | `bmux/core/config.blood` |
| Alt+`h`/`j`/`k`/`l`, Alt+`q`/`w`, Ctrl+Left/Right | tiling shortcuts | `bitty/README.md` shortcut row |

A key one project cannot avoid (bps settings open on F2) still has a letter path
for everything done daily: `Enter`, `/`, `e`, `?`, `q` (`bps/README.md`). Never
make an F-key the only route to a daily action.

Typing wins. While the console holds text, printable keys edit it and the
browser shortcuts stay off (`banger/app/tui/app.blood`, `app_console_key`), and
the console hint is a character drawn in reverse (`banger/app/tui/view.blood`,
`view_console`).

## Footer

The footer lists the keys that work in the current mode, not a fixed legend.
bps swaps its footer for `dash_footer(s)` while a prompt, a message or a pending
prefix is live (`bps/src/classic.blood`). banger shows a hint only while a key
prefix is pending, as `("g", "move to=0")` (`banger/app/tui/app.blood`,
`app_hints`, and the test "hints appear only while a key prefix is pending" in
`banger/app/tui/app_tests.blood`).

`pkg/tui` ships the widgets: `status_bar` and `key_hints` take a `Vec<KeyHint>`
(`banger/pkg/tui/kit/chrome.blood`). Use them instead of hand-drawing a line.

## Status line

Two grammars are in use. Pick one and keep it.

- Blocks: an emoji-led label, a gap, then the value; blocks are separated by
  `│` (`bar/app/layout.blood`; the gap is a Pango span with
  `letter_spacing="20480"`).
- One-row tab strip: the focused slot takes the cursor colour with black text,
  the others the theme background with foreground text; the strip appears only
  with more than one shell (`bitty/app/render.blood`,
  `bitty/app/tabs.blood` `show_strip`).
- Text status: left side is the message or the selected row's details, right
  side is the count and the cursor place, as `"  ${marked} marked  ${at}"`
  (`banger/app/tui/view.blood`, `view_status` and `view_place`).

Every value is paired with a word. A colour never carries a state by itself:
the blood-ux token table records the CLI rule that a status word travels with
its colour (`burn/core/style.blood`), and bitty keeps a focus frame as well as
the red outline (`bitty/app/theme.blood`, `FOCUS_R`).

## State matrix

| State | What the frame shows | Evidence |
|---|---|---|
| loading | the word, in the faint ink | `banger/app/tui/view.blood` (`"loading"`, `ansi(8)`) |
| empty | the word, distinct from loading, only once loaded | `banger/app/tui/view.blood` (`!col.loaded`) |
| no match | a sentence naming the query result | `boutme/web/explorer.js` (`"No matching projects."`) |
| error | the message plus the next step | `banger/app/tui/view.blood` (column `col.error` in `ansi(1)`), `banger/app/tui/cli.blood` (`try 'banger --help'`) |
| too small | one word, before any other layout | `banger/app/tui/view.blood` (`view_fits`: 30 columns and 6 rows) |

A narrow screen re-lays out rather than clipping: banger drops the preview
column under 100 columns and stacks it under the two columns
(`banger/app/tui/view.blood`, `view_columns`).

## Selection identity

Keep the selected thing by identity, not by position, so a refresh keeps the
place. Tabs carry ids that are never reused and panes find their tab by id
(`bitty/app/tabs.blood`); a folder column keeps its own `cursor` and `top`
(`banger/core/browser.blood`).

## Colour depth

`Tone` and `Ink` resolve at rgb, c256 and c16; an app names the role, never a
raw value (`bitty/vendor/ui.tokens/theme.blood`, `bitty/vendor/ui.tokens/README.md`,
and the [token table](../../blood-ux/references/tokens.md)). The token table
lists every role with all three depths.
