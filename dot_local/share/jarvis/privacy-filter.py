#!/usr/bin/env python3
"""Jarvis egress filter for Discord.
Adapted from Firstmate bin/fm-discord-privacy-filter.py (github.com/kunchenguid/firstmate).

Reads candidate outbound text on stdin. Exits non-zero if the text contains
local résumé artifacts, PII, secrets, or an unsafe code fence. On success writes
the sanitized text to stdout. The Discord channel server aborts the send on any
non-zero exit or timeout.
"""
import re
import sys

DENY_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN " + r"[^-\n]*" + r"PRIVATE KEY-----")),
    ("discord token assignment", re.compile(r"(?i)\bDISCORD_BOT_TOKEN\s*=")),
    ("credential assignment", re.compile(
        r"(?i)\b(?:token|password|passwd|secret|api[_-]?key|authorization|cookie)\s*[:=]\s*\S+")),
    ("bearer token", re.compile(r"(?i)\bBearer\s+\S+")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,})")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")),
    ("resume directory", re.compile(r"(?i)(?:^|[\s\"'`(])resumes?/")),
    ("resume artifact", re.compile(r"(?i)[^\s\"'`]*\.(?:tex|pdf)\b")),
    ("resume filename", re.compile(r"(?i)\bkevin[-_ ]mok[-_ ]resume\b")),
    ("resume bullet bank", re.compile(r"(?i)\bresume-bullet-bank\b")),
    ("name PII", re.compile(r"\bKevin\s+Mok\b", re.IGNORECASE)),
    ("email PII", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("phone PII", re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)")),
    ("LinkedIn PII", re.compile(r"(?i)linkedin\.com/in/")),
]


def strip_large_code_blocks(text):
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        if not re.match(r"^\s*```", lines[i]):
            out.append(lines[i])
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not re.match(r"^\s*```\s*$", lines[j]):
            j += 1
        closed = j < len(lines)
        body_count = j - i - 1
        if body_count > 10:
            out.append(f"[code block omitted: {body_count} lines]")
        else:
            out.extend(lines[i:(j + 1 if closed else j)])
        i = j + 1 if closed else j
    return "\n".join(out)


def main():
    try:
        raw = sys.stdin.buffer.read().decode("utf-8")
    except UnicodeDecodeError:
        sys.stderr.write("invalid utf-8\n")
        return 4
    sanitized = strip_large_code_blocks(raw)
    for label, pattern in DENY_PATTERNS:
        if pattern.search(sanitized):
            sys.stderr.write(f"blocked: {label}\n")
            return 3
    sys.stdout.write(sanitized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
