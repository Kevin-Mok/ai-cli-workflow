"""Detect and repair rich-copy residue on the X11 CLIPBOARD selection.

A rich source (browser or GUI copy of emoji rendered as images) can put
U+FFFC (object replacement) and U+FEFF (BOM) markers into the plain-text
clipboard, usually beside a literal ``:shortcode:``. Pasting that text shows
``￼￼￼￼￼:link:`` garbage. This module removes the residue and maps a shortcode to
its emoji only when an object marker stood immediately beside it, so no
unrelated text is rewritten.

It also reports leaked image-only ``xclip`` owners: while such a process owns
CLIPBOARD, a ``UTF8_STRING`` request returns raw image bytes and a TARGETS-aware
app pastes nothing.

Usage:
    clipboard_rich_copy_residue.py [fix] [--dry-run] [--min-age SECONDS]
    clipboard_rich_copy_residue.py status
    clipboard_rich_copy_residue.py clean [--dry-run] [--input PATH [--output PATH]]
    clipboard_rich_copy_residue.py reap [--dry-run] [--min-age SECONDS]

Exit codes: 0 clean/fixed, 1 defect found or repair failed, 2 usage error.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field

RESIDUE = ("\ufeff", "\ufffc")
BOM = "\ufeff"
OBJECT = "\ufffc"
SHORTCODE = re.compile(r":([A-Za-z0-9_+-]+):")
EMOJI = {
    "link": "\U0001F517",
    "drop_of_blood": "\U0001FA78",
    "warning": "\u26a0\ufe0f",
    "rocket": "\U0001F680",
    "sparkles": "\u2728",
    "white_check_mark": "\u2705",
    "x": "\u274c",
}
CACHE_DIR = os.path.join(
    os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")),
    "clipboard-doctor",
)


@dataclass
class Sanitized:
    text: str
    bom: int = 0
    objects: int = 0
    mapped: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return self.bom or self.objects


def sanitize(text: str) -> Sanitized:
    """Return text with object/BOM residue removed and evidence gated emoji mapping."""
    result = Sanitized(text="")
    out: list[str] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if char == BOM:
            result.bom += 1
            index += 1
            continue
        if char == OBJECT:
            cursor = index
            objects = 0
            while cursor < length and text[cursor] in RESIDUE:
                if text[cursor] == OBJECT:
                    objects += 1
                else:
                    result.bom += 1
                cursor += 1
            result.objects += objects
            probe = cursor
            while probe < length and text[probe] == " ":
                probe += 1
            match = SHORTCODE.match(text, probe)
            if match:
                if match.group(1) in EMOJI:
                    emoji = EMOJI[match.group(1)]
                    out.append(emoji)
                    if match.group(1) not in result.mapped:
                        result.mapped.append(match.group(1))
                else:
                    out.append(match.group(0))
                    if match.group(1) not in result.unknown:
                        result.unknown.append(match.group(1))
                index = match.end()
                continue
            index = cursor
            continue
        out.append(char)
        index += 1
    result.text = "".join(out)
    return result


def _run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, timeout=15)


def clipboard_targets() -> list[str]:
    if not shutil.which("xclip"):
        raise RuntimeError("xclip is required for the live clipboard")
    proc = _run(["xclip", "-selection", "clipboard", "-o", "-t", "TARGETS"])
    if proc.returncode != 0:
        raise RuntimeError(f"cannot read clipboard TARGETS: {proc.stderr.strip()}")
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def has_text_target(targets: list[str]) -> bool:
    return any(
        target in {"UTF8_STRING", "TEXT", "STRING"}
        or target.startswith("text/plain")
        for target in targets
    )


def read_clipboard_text() -> str:
    proc = _run(["xclip", "-selection", "clipboard", "-o", "-t", "UTF8_STRING"])
    if proc.returncode != 0:
        raise RuntimeError(f"cannot read clipboard text: {proc.stderr.strip()}")
    return proc.stdout


def backup(text: str) -> str:
    os.makedirs(CACHE_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    path = os.path.join(CACHE_DIR, f"pre-clean-{stamp}.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def write_clipboard_text(text: str) -> None:
    # xclip owns the selection until another client takes it and reads the source
    # path lazily on the first paste request, so it never exits and the file must
    # stay readable afterwards. Detach it instead of waiting for it.
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, "current-selection.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    subprocess.Popen(
        ["xclip", "-selection", "clipboard", path],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    deadline = time.time() + 5
    while time.time() < deadline:
        if sanitize(read_clipboard_text()).text == sanitize(text).text:
            return
        time.sleep(0.1)
    raise RuntimeError("clipboard did not accept the cleaned text within 5s")


def _image_clipboard_owners() -> list[tuple[int, int, str]]:
    """Return (pid, age_seconds, cmdline) for xclip processes copying images."""
    found: list[tuple[int, int, str]] = []
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        pid = int(entry)
        if pid == os.getpid():
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as handle:
                raw = handle.read()
            with open(f"/proc/{pid}/comm", "r", encoding="utf-8") as handle:
                comm = handle.read().strip()
            stat = open(f"/proc/{pid}/stat", "r", encoding="utf-8").read().split()
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if comm != "xclip":
            continue
        cmdline = raw.replace(b"\0", b" ").decode("utf-8", "replace").strip()
        if not any(token.startswith("image/") for token in cmdline.split()):
            continue
        # starttime is clock ticks since boot, so pair it with /proc/uptime.
        hz = os.sysconf("SC_CLK_TCK")
        with open("/proc/uptime", "r", encoding="utf-8") as handle:
            uptime = float(handle.read().split()[0])
        age = int(max(uptime - int(stat[21]) / hz, 0))
        found.append((pid, age, cmdline))
    return found


def reap(min_age: int = 60, dry_run: bool = False) -> list[str]:
    removed: list[str] = []
    for pid, age, cmdline in _image_clipboard_owners():
        if age < min_age:
            continue
        if dry_run:
            removed.append(f"would kill {pid} ({age}s) {cmdline}")
            continue
        try:
            os.kill(pid, 15)
        except ProcessLookupError:
            continue
        removed.append(f"killed {pid} ({age}s) {cmdline}")
    return removed


def _print_report(sanitized: Sanitized, where: str) -> None:
    print(f"clipboard source: {where}")
    print(
        f"residue: {sanitized.bom} BOM, {sanitized.objects} object marker(s)"
        if sanitized.changed
        else "residue: none"
    )
    if sanitized.mapped:
        print(f"mapped shortcodes: {', '.join(sanitized.mapped)}")
    if sanitized.unknown:
        print(f"unmapped shortcodes kept literal: {', '.join(sanitized.unknown)}")


def command_status(_args: argparse.Namespace) -> int:
    defects = 0
    try:
        targets = clipboard_targets()
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"targets: {' '.join(targets) or '(none)'}")
    if not has_text_target(targets):
        print("DEFECT: no text target; a text paste returns nothing or raw image bytes")
        defects += 1
    stale = [item for item in _image_clipboard_owners() if has_text_target(targets)]
    if stale:
        print(f"DEFECT: {len(stale)} leaked image-only xclip process(es) survived the selection change")
        for pid, age, cmdline in stale:
            print(f"  {pid} ({age}s) {cmdline}")
        defects += 1
    try:
        text = read_clipboard_text()
    except RuntimeError as error:
        print(f"DEFECT: {error}")
        return 1
    sanitized = sanitize(text)
    _print_report(sanitized, "live CLIPBOARD")
    if sanitized.changed:
        print("DEFECT: rich-copy residue present; run this script with 'clean'")
        defects += 1
    return 1 if defects else 0


def command_clean(args: argparse.Namespace) -> int:
    if args.input:
        with open(args.input, "r", encoding="utf-8") as handle:
            text = handle.read()
        sanitized = sanitize(text)
        _print_report(sanitized, args.input)
        if not sanitized.changed:
            print("OK: nothing to clean")
            return 0
        if args.dry_run:
            print("--- would become ---")
            print(sanitized.text)
            return 1
        backup(text)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(sanitized.text)
        return 0
    return _clean_live(args.dry_run)


def _clean_live(dry_run: bool) -> int:
    try:
        targets = clipboard_targets()
        if not has_text_target(targets):
            print(f"ERROR: clipboard has no text target ({' '.join(targets) or 'none'})", file=sys.stderr)
            return 1
        text = read_clipboard_text()
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    sanitized = sanitize(text)
    _print_report(sanitized, "live CLIPBOARD")
    if not sanitized.changed:
        print("OK: nothing to clean")
        return 0
    if dry_run:
        print("--- would become ---")
        print(sanitized.text)
        return 1
    print(f"backup: {backup(text)}")
    write_clipboard_text(sanitized.text)
    readback = sanitize(read_clipboard_text())
    if readback.changed:
        print("ERROR: residue still present after write", file=sys.stderr)
        return 1
    print("OK: live clipboard cleaned")
    return 0


def command_fix(args: argparse.Namespace) -> int:
    """Default repair: clean the live text selection, then reap leaked owners."""
    code = _clean_live(args.dry_run)
    print("--- leaked image-only xclip owners ---")
    reap_args = argparse.Namespace(min_age=args.min_age, dry_run=args.dry_run)
    reap_code = command_reap(reap_args)
    if code != 0:
        return code
    return 1 if args.dry_run and reap_code else 0


def command_reap(args: argparse.Namespace) -> int:
    try:
        targets = clipboard_targets()
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if not has_text_target(targets):
        print("SKIP: an image is still the active selection; nothing to reap")
        return 0
    removed = reap(min_age=args.min_age, dry_run=args.dry_run)
    for line in removed:
        print(line)
    if not removed:
        print("OK: no leaked image-only xclip owners")
        return 0
    return 1 if args.dry_run else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    subparsers = parser.add_subparsers(dest="command")
    fix = subparsers.add_parser("fix", help="clean the live selection and reap leaks (default)")
    fix.add_argument("--dry-run", action="store_true")
    fix.add_argument("--min-age", type=int, default=60)
    subparsers.add_parser("status", help="report clipboard residue and leaks")
    clean = subparsers.add_parser("clean", help="remove residue from text")
    clean.add_argument("--dry-run", action="store_true")
    clean.add_argument("--input", help="read text from this file instead of CLIPBOARD")
    clean.add_argument("--output", help="write cleaned text here (needs --input)")
    reap_parser = subparsers.add_parser("reap", help="kill leaked image-only xclip owners")
    reap_parser.add_argument("--dry-run", action="store_true")
    reap_parser.add_argument("--min-age", type=int, default=60)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        args.command = "fix"
        args.dry_run = False
        args.min_age = 60
    if args.command == "clean" and args.output and not args.input:
        parser.error("--output needs --input")
    handler = {
        "fix": command_fix,
        "status": command_status,
        "clean": command_clean,
        "reap": command_reap,
    }[args.command]
    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
