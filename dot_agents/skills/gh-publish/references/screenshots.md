# README Screenshots

Use this file when the audited repo has a visible surface: a web UI, a TUI, a
CLI workflow worth showing, a desktop app, or a live dashboard. Capture real
state, put the strongest image first, and keep the set small.

## Decide The Set

- Prefer 2-3 images. One is acceptable when the repo has a single surface.
- Hero: the main surface at a realistic size, populated with believable data.
- Proof: the core interaction or output the repo is proud of.
- Context: only when a workflow or architecture is genuinely visual.
- Skip decoration, badges and stock imagery; they cost bytes and prove nothing.

## Capture Real State

- Web UI: use the `playwright` skill (`playwright-cli screenshot`) or
  `chrome-devtools-axi`. Start the app read-only if needed and wait for real
  data, not a spinner or an empty state.
- TUI and terminal: open the real TUI or run the real command, size the window
  to a readable width, then capture the window (`maim`/`scrot`, or
  `scripts/i3-screenshot` when installed).
- Desktop: capture the window, not the whole screen, unless the screen is the
  product.
- Set a stable viewport (wide enough for prose, tall enough to show output) and
  keep every image from the same session consistent.

## Keep Secrets Out

- Exclude tokens, keys, private repository names, personal paths, email
  addresses, private URLs, notes and messages that are not public.
- Prefer synthetic-but-real fixtures for web apps and public sample data for
  dashboards.
- Re-read the saved PNG before committing; reject any image you would not post
  publicly.

## Store And Reference

- Write files to `assets/<kebab-name>.<ext>` at the repo root, using PNG for UI,
  JPEG or WEBP for photographic or large captures.
- Reference them with relative paths, never leading `/` or absolute paths.
- Markdown: `![<alt text>](assets/<name>.png)`. HTML:
  `<img src="assets/<name>.png" alt="<alt text>" width="100%">`.
- Give every image meaningful alt text; add one short caption when the image
  alone does not explain itself.
- Place the hero immediately after the title or the opening hook; put proof
  images beside the section they illustrate.
- Cap width near 1600 px and size near 1 MB unless detail needs more; a file
  larger than 3 MB goes through Git LFS in repos that require it.

## Verify

- Confirm every referenced path exists on disk in the change.
- Run the repo helper gate (`scripts/readme` where installed) so broken image
  references and late hero placement fail instead of shipping.
- If no surface can be reached, report `capture: unavailable (<reason>)` and
  keep the README text-only rather than faking proof.
