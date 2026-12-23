#!/usr/bin/env python3
"""Build a GitHub-dark skill eval review page from a skill-creator workspace.

Runs skill-creator's own generate_review.py in --static mode, then adds the
GitHub dark palette, renders .html outputs in iframes instead of raw source,
and drops .keep placeholder blocks.

Usage:
  scripts/dark_review.py <workspace> [--out PATH] [--skill-name NAME]
                         [--benchmark PATH] [--previous PATH] [--print-only]

Exit codes: 0 written, 1 bad arguments or missing inputs, 2 generator failed.
"""

import argparse
import glob
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

VARIANTS = ('cli_review.html', 'viewer.html')
DARK_CSS = """
    :root {
      --bg: #0d1117;
      --surface: #161b22;
      --border: #30363d;
      --text: #f0f6fc;
      --text-muted: #8b949e;
      --accent: #58a6ff;
      --accent-hover: #79c0ff;
      --green: #3fb950;
      --green-bg: rgba(63, 185, 80, 0.15);
      --red: #f85149;
      --red-bg: rgba(248, 81, 73, 0.15);
      --header-bg: #010409;
      --header-text: #f0f6fc;
    }
    html, body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
      color-scheme: dark;
      background: var(--bg);
      color: var(--text);
    }
    .output-file-content pre { background: #161b22; color: #f0f6fc; }
    .output-file-content iframe {
      height: 70vh;
      background: #0d1117;
      border: 1px solid var(--border);
      border-radius: 6px;
    }
"""

DARK_JS = """
  // GitHub-dark review additions: preview HTML outputs, hide .keep placeholders.
  function darkReviewEnhance() {
    for (const block of document.querySelectorAll(".output-file")) {
      const name = block.querySelector(".output-file-header span")?.textContent || "";
      if (name === ".keep" || name.endsWith(".keep")) {
        block.remove();
        continue;
      }
      if (!/^\\.html?$/i.test(name.slice(name.lastIndexOf(".")))) continue;
      const content = block.querySelector(".output-file-content");
      const pre = content?.querySelector("pre");
      if (!content || !pre) continue;
      const source = pre.textContent;
      const frame = document.createElement("iframe");
      frame.sandbox = "allow-scripts allow-same-origin allow-popups";
      frame.srcdoc = source;
      frame.title = name;
      const toggle = document.createElement("a");
      toggle.className = "dl-btn";
      toggle.textContent = "View source";
      toggle.style.cursor = "pointer";
      toggle.style.marginLeft = "8px";
      let shown = false;
      toggle.addEventListener("click", () => {
        shown = !shown;
        frame.style.display = shown ? "none" : "";
        pre.style.display = shown ? "" : "none";
        toggle.textContent = shown ? "View preview" : "View source";
      });
      pre.style.display = "none";
      content.appendChild(frame);
      block.querySelector(".output-file-header").appendChild(toggle);
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => setTimeout(darkReviewEnhance, 0));
  } else {
    setTimeout(darkReviewEnhance, 0);
  }
"""


def find_generator():
    for pattern in ("~/.claude/skills/**/skill-creator/eval-viewer/generate_review.py",
                    "~/.agents/skills/**/skill-creator/eval-viewer/generate_review.py",
                    "~/.claude/plugins/**/skill-creator/eval-viewer/generate_review.py"):
        hits = sorted(glob.glob(str(Path(pattern).expanduser()), recursive=True))
        if hits:
            return Path(hits[0])
    return None


def inject(html, css, js):
    head = html.find("</head>")
    if head < 0:
        raise ValueError("generated page has no </head>")
    body = html.rfind("</body>")
    if body < 0:
        raise ValueError("generated page has no </body>")
    return (html[:head] + f"<style>{css}</style>" + html[head:body]
            + f"<script>{js}</script>" + html[body:])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("workspace", type=Path, help="skill-creator workspace with an iteration directory")
    parser.add_argument("--out", type=Path, help="output HTML (default: <workspace>/review-dark.html)")
    parser.add_argument("--skill-name", default="")
    parser.add_argument("--benchmark", type=Path, help="benchmark.json to include")
    parser.add_argument("--previous", type=Path, help="previous iteration workspace")
    parser.add_argument("--print-only", action="store_true", help="print the output path without writing")
    args = parser.parse_args()

    if not args.workspace.is_dir():
        print(f"dark_review: workspace not found: {args.workspace}", file=sys.stderr)
        return 1
    generator = find_generator()
    if generator is None:
        print("dark_review: skill-creator generate_review.py not found", file=sys.stderr)
        return 1
    out = args.out or args.workspace / "review-dark.html"
    if args.print_only:
        print(out)
        return 0

    with tempfile.TemporaryDirectory(prefix="dark-review-") as tmp:
        tmp_page = Path(tmp) / "review.html"
        cmd = [sys.executable, str(generator), str(args.workspace), "--static", str(tmp_page)]
        if args.skill_name:
            cmd += ["--skill-name", args.skill_name]
        if args.benchmark:
            cmd += ["--benchmark", str(args.benchmark)]
        if args.previous:
            cmd += ["--previous-workspace", str(args.previous)]
        run = subprocess.run(cmd, capture_output=True, text=True)
        if run.returncode != 0:
            print(run.stdout + run.stderr, file=sys.stderr)
            return 2
        html = tmp_page.read_text()
    out.write_text(inject(html, DARK_CSS, DARK_JS))
    print(json.dumps({"written": str(out), "bytes": out.stat().st_size}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
