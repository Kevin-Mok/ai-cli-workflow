# Clipboard rich-copy residue repair

## Symptom

User reported the X11 clipboard as "totally cooked". The live CLIPBOARD selection
contained object-replacement residue instead of emoji:

```text
'\ufeff\ufffc\ufffc\ufffc\ufffc\ufffc:link:\ufeff\ufeff\ufeff\ufeff\ufeff **bloodstack.dev** — 28 tools and games, all built in public.'
'\ufeff\ufffc\ufffc\ufffc\ufffc\ufffc:drop_of_blood:\ufeff\ufeff\ufeff\ufeff\ufeff Blood pays every frame. Pre-alpha, no dead pixels, proof on every card.'
```

Pasting that text shows `￼￼￼￼￼:link:...` garbage. A second, quiet failure mode
exists beside it: an image-only clipboard owner (`xclip -t image/png`) answers a
`UTF8_STRING` request with raw PNG bytes and advertises no text target, so a
TARGETS-aware app pastes nothing.

## Lookup record

- Query: `clipboard`.
- Matches: `local-codex-rendered-command-copy` (no applicable remedy; rendering,
  not clipboard bytes), `local-i3-keybinding-execution-path` (bind i3 to a simple
  helper; supports that i3-launched `xclip` copies are only verified through the
  helper).
- Applicability: neither covers corrupted clipboard *content*. Fresh reproducer
  required; `fix-search clipboard` had no registered fix.

## Evidence

- X transport is clean: `🔗`/`🩸`/`—` round-trip byte-identical through `xclip`
  and `xsel`, so the corruption predates the X clipboard.
- Residue is content-only: U+FEFF (BOM) runs and U+FFFC (object replacement) runs
  around a literal `:emoji:` shortcode.
- `/home/kevin/scripts/i3-screenshot` copies images with
  `xclip -selection clipboard -target image/png -in "$image"`; an image copy then
  advertises only `image/png` and `UTF8_STRING` returns PNG bytes.
- An orphaned `xclip -selection clipboard -t image/png` (ppid 1, 2h old) survived a
  later text copy instead of exiting on SelectionClear (reaped during diagnosis).

## Assumption

The mangled text was produced by a rich source (browser/GUI copy of emoji rendered
as images) before it reached X; the exact source app is unrecovered. The durable
repair therefore targets the residue itself plus the leaked image owner, not an
unknown producer.

## Work

- [x] `dot_agents/skills/postmortem-memory-fix/scripts/clipboard_rich_copy_residue.py`:
      pure `sanitize()` dropping U+FEFF/U+FFFC and mapping a shortcode to its emoji
      only when an object stood immediately beside it; backup before write.
- [x] `.../scripts/executable_fix-clipboard-rich-copy-residue.sh`: bash entry point
      (registry runs scripts with bash), live-clipboard and file modes, `--dry-run`,
      `--plain`, `--reap` for leaked image-only owners.
- [x] `tests/test_clipboard_rich_copy_residue.py`: offline unit tests plus an
      isolated-X integration test keeping the live selection untouched.
- [x] Postmortem `docs/postmortem/2026-12-30-clipboard-rich-copy-residue.md` with
      hash, ledger finding `local-clipboard-rich-copy-residue` in
      `references/editing-shell-transport.md`, reciprocal `sources.json` entries.
- [x] Register permanent fix `local-clipboard-rich-copy-residue` in
      `permanent-fixes.json`; run `check`, `fix-list`, `fix-run --dry-run`.
- [x] Restore the live clipboard to the clean text and `refresh-config`.

## Verification

- RED: `status` reports residue; `sanitize` on the real fixture yields
  `🔗 **bloodstack.dev** — ...` and `🩸 Blood pays every frame. ...`.
- GREEN: `--clipboard` clean rewrites the live selection; `xclip -o` reproduces the
  clean bytes; idempotent rerun changes nothing.
- Image-owner RED: image copy leaves only `image/png`; `reap` removes the leaked
  process and leaves the current selection intact.
- Tests pass under `python3 -m unittest`.

## Risks

- Mapping a shortcode to an emoji is a content guess; gated on adjacent U+FFFC
  evidence and limited to a small explicit table. Unknown shortcodes stay literal
  and are reported.
- Rewriting CLIPBOARD discards the previous owner's selection; the pre-clean copy
  is backed up under `~/.cache/clipboard-doctor/`.

## Result

Committed as `fix(clipboard): repair rich-copy residue and leaked image owners`.

- Live RED: `12 BOM, 10 object marker(s)`, exit 1. `fix-run
  local-clipboard-rich-copy-residue` rewrote the selection; `xclip -o` then
  returned `🔗 **bloodstack.dev** — …` and `🩸 Blood pays every frame. …` byte
  for byte, and the saved pre-clean backup matched the cooked original.
- Idempotent rerun reported `nothing to clean`; `12` focused tests pass.
- `check --postmortem`, `fix-list` and `fix-run` all exited 0; the fix is
  deployed to `~/.agents/skills/postmortem-memory-fix/scripts/` and the live
  `fix-clipboard-rich-copy-residue.sh status` exits 0.
- Image owner and leaked pipe-fed owner probes behaved as recorded in the
  postmortem.
