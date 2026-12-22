# KM Changes

Upstream: wallpants/github-preview.nvim @ 785fb945981799ca090df25617c3be6f76df5d4c

## Local changes
- `5e7e229` GitHub-exact dark styling in `app/web/static/km-github.css` (linked last in `app/web/index.html`) and `scripts/style-probe.js`.
- `e59133c` live nvim-to-browser sync on `CursorMoved`, `CursorMovedI` and `WinScrolled`.
- `07d0aad` browser-to-nvim scroll sync via `browser_scroll`, `lineAtScroll`, `applyBrowserScroll` and scroll-loop guards.
- `a5cdfc6` open preview with configurable `browser_cmd`, defaulting to Chrome `--app`.
- Left collapsible Markdown table-of-contents sidebar (`table-of-contents.tsx`, `toc.ts`), collapsed by default; remove top-level Explorer sidebar from app layout.
- Default 250% preview zoom in `app/web/static/km-github.css` and `app/web/index.tsx` (normalizes per-origin Chrome zoom once on load; browser zoom keys still work).
- Preview raw HTML `<img src>` tags (`resolveImageSrc` in `app/web/components/markdown/post-process.ts`): they now resolve against the current file's directory through the local image route, so `../public/...` and repo-root images render instead of showing a broken image.
- Keep repo root detection when `single_file` is set (`lua/github-preview/functions.lua`): relative images and links resolve against the repo, not the file's folder; single-file mode now only affects navigation.
- Return 404 for missing image files instead of Bun's 500 (`app/server/index.ts`).
