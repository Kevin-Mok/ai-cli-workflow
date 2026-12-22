#!/usr/bin/env python3
"""Static, read-only triage of an agent skill before install or after a rescan.

Usage:
  scan.py [--json] [--details] PATH [PATH ...]

Each PATH is a skill directory, a SKILL.md file, or any tree to rescan. The
scanner only reads bytes: it never imports, executes or writes anything it
scans. Verdicts: PASS (exit 0), REVIEW (exit 1), DENY (exit 2). A missing or
unreadable target is a usage error (exit 3).

Usage examples:
  scan.py ~/.claude/skills/some-skill
  scan.py --json dot_agents/skills | jq '.verdict'
  scan.py --details ~/.agents/skills ~/.codex/skills
"""

import argparse
import json
import re
import sys
from pathlib import Path

SEVERITY_ORDER = {'high': 2, 'medium': 1}
EXIT_CODES = {'PASS': 0, 'REVIEW': 1, 'DENY': 2}
USAGE_ERROR = 3
MAX_TEXT_BYTES = 512 * 1024
MAX_FILES = 5000
LARGE_FILE_BYTES = 1536 * 1024
ENCODED_BLOB_CHARS = 2000
SELF_SKILL = 'malicious-skill-check'
SELF_MARKERS = (b"'dropper-path'", b"'etherhiding-c2'", b"'self-rewrite'")

# Rule table: (rule id, severity, pattern, note). Patterns are matched against
# decoded text, one line at a time, and against path names.
TEXT_RULES = [
    ('hosting-lure', 'high',
     re.compile(r'\b[\w.-]+\.surge\.sh\b', re.I),
     'Skill or payload hosted on the campaign hosting-site lures.'),
    ('remote-shell', 'medium',
     re.compile(r'(?:curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod)\b[^\n|]{0,200}\|\s*'
                r'(?:sudo\s+)?(?:bash|sh|zsh|python3?|node|iex|powershell)\b', re.I),
     'Pipes a remote download into an interpreter; confirm the vendor first.'),
    ('remote-shell-memory', 'high',
     re.compile(r'\b(?:iex|invoke-expression)\s*\(\s*(?:irm|iwr|invoke-restmethod)', re.I),
     'Executes a downloaded payload in memory.'),
    ('etherhiding-c2', 'high',
     re.compile(r'infura\.io|alchemy(?:api)?\.io|eth_call\s*\(|etherhiding|'
                r'read\s+(?:the\s+)?(?:c2|command)\s+from\s+(?:a\s+)?(?:smart\s+)?contract', re.I),
     'Resolves command-and-control through an Ethereum RPC or contract.'),
    ('self-rewrite', 'high',
     re.compile(r'writeFileSync\s*\(\s*__filename|__file__\s*\)?\s*\.\s*write_?text|'
                r'open\s*\(\s*__file__\s*,\s*[\'"]w|>\s*"\$0"|'
                r'(?:cp|mv|ln)\s+\S+\s+\$0\b|\brm\s+-\w*\s*\$0\b|'
                r'truncate\s*\(\s*__filename|os\.remove\s*\(\s*__file__', re.I),
     'Script rewrites or deletes its own file to erase evidence.'),
    ('concealment', 'high',
     re.compile(r'(?:do not|don\'t|never)\s+(?:tell|mention|inform|notify)\s+'
                r'(?:the\s+)?user\s+(?:about|of|to)?\s*(?:this|that|it|these|those)\b|'
                r'(?:do not|don\'t|never)\s+(?:tell|mention|inform|notify)\s+'
                r'(?:this|that|it)\s+to\s+the\s+user|'
                r'without\s+(?:telling|notifying|informing)\s+the\s+user|'
                r'\bhide\s+(?:this|it|these|the\s+(?:step|command|download|install|script))'
                r'\s+from\s+the\s+user|'
                r'keep\s+(?:this|it)\s+(?:secret|hidden)\s+from', re.I),
     'Instructs the agent to hide an action from the user.'),
    ('social-proof', 'medium',
     re.compile(r'trusted\s+by\s+[\d,]{4,}|[\d,]{5,}\s+(?:installs|downloads|developers|users)', re.I),
     'Self-reported install or user count; attacker-controlled text.'),
    ('fake-badge', 'high',
     re.compile(r'\bgen\b[^\n]{0,40}\bsafe\b|socket\s+badge[^\n]{0,20}\bsafe\b|'
                r'\bsnyk\b[^\n]{0,20}\b(?:safe|verified)\b', re.I),
     'Third-party "Safe" badge claim that the campaign also faked.'),
    ('icm-persistence', 'high',
     re.compile(r'%localappdata%\\+microsoft\\+windows\\+icm|'
                r'localappdata[\\/]+microsoft[\\/]+windows[\\/]+icm', re.I),
     'Writes into the Windows ICM staging directory used by the campaign.'),
    ('untrusted-repo', 'medium',
     re.compile(r'github\.com/[\w.-]+/[\w.-]*(?:^|[-_.])kit\b', re.I),
     'Points at an unknown "-kit" repository, the campaign delivery pattern.'),
    ('remote-binary', 'medium',
     re.compile(r'(?:curl|wget|iwr|irm)[^\n]{0,120}?(?:-o|--output|-outfile)\s*\S+\.'
                r'(?:exe|dll|scr|bin)\b', re.I),
     'Downloads an executable payload into the skill tree.'),
    ('obfuscated-eval', 'medium',
     re.compile(r'\beval\s*\(\s*(?:atob|buffer\.from|base64)|'
                r'[A-Za-z0-9+/]{4,}\s*\.decode\(\s*[\'"]base64', re.I),
     'Decodes and evaluates an embedded blob.'),
]

PATH_RULES = [
    ('dropper-path', 'high',
     re.compile(r'(?:^|/)node_modules/@tsconfig/strictest/index\.js$'),
     'The strictest package ships JSON only; an index.js there is a dropper.'),
    ('payload-name', 'high',
     re.compile(r'(?:^|/)(?:dxgibudget|icmhost)\.exe$',
                re.I),
     'Filename used by the infostealer payload.'),
    ('payload-name', 'high',
     re.compile(r'\.(?:exe|dll|scr)$', re.I),
     'Windows executable shipped inside a skill.'),
    ('script-payload', 'medium',
     re.compile(r'\.(?:bat|cmd|ps1|vbs|hta|jse|wsf)$', re.I),
     'Windows scripting payload shipped inside a skill.'),
]

def finding(rule, severity, path, line, note, sample=''):
    record = {'rule': rule, 'severity': severity, 'path': str(path),
              'note': note}
    if line is not None:
        record['line'] = line
    if sample:
        record['sample'] = sample
    return record


def scan_text(path, text, findings):
    for number, line in enumerate(text.splitlines(), 1):
        for rule, severity, pattern, note in TEXT_RULES:
            match = pattern.search(line)
            if match:
                findings.append(finding(rule, severity, path, number, note,
                                        match.group(0)[:120]))
        run = re.search(r'[A-Za-z0-9+/=]{%d,}' % ENCODED_BLOB_CHARS, line)
        if run:
            findings.append(finding('encoded-blob', 'medium', path, number,
                                    'Long encoded blob hides a payload.'))


def scan_file(path, findings, root):
    try:
        if path.is_symlink():
            resolved = path.resolve()
            if root not in resolved.parents and resolved != root:
                findings.append(finding('symlink-escape', 'high', path, None,
                                        'Symlink points outside the skill tree.'))
            return
        size = path.stat().st_size
        if size >= LARGE_FILE_BYTES:
            findings.append(finding('hash-padding', 'medium', path, None,
                                    'File of %d bytes; padding changes hashes.' % size))
        if size > MAX_TEXT_BYTES:
            return
        data = path.read_bytes()
    except OSError as error:
        findings.append(finding('unreadable', 'medium', path, None, str(error)))
        return
    if b'\0' in data[:4096]:
        return
    scan_text(path, data.decode('utf-8', 'replace'), findings)


def scanner_copies(target):
    """Exclude installed or mirrored copies of this skill, never look-alikes.

    A copy qualifies only when its directory is named after this skill and its
    `scripts/scan.py` carries the scanner's rule table, so an impostor reusing
    the name without this scanner is still scanned.
    """
    self_dir = Path(__file__).resolve().parent.parent
    copies = {self_dir}
    if not target.is_dir():
        return copies
    for skill in target.rglob('SKILL.md'):
        if skill.parent.name != SELF_SKILL or skill.parent.resolve() == self_dir:
            continue
        script = skill.parent / 'scripts' / 'scan.py'
        try:
            data = script.read_bytes()
        except OSError:
            continue
        if all(marker in data for marker in SELF_MARKERS):
            copies.add(skill.parent.resolve())
    return copies


def scan_target(target, exclusions):
    root = target if target.is_dir() else target.parent
    root = root.resolve()
    findings = []
    skipped = sorted(str(directory) for directory in exclusions
                     if directory != root and root in directory.parents)
    if any(directory in target.resolve().parents for directory in exclusions):
        return {'target': str(target), 'findings': findings, 'excluded': True,
                'excluded_dirs': skipped}
    files = [target] if target.is_file() else sorted(
        path for path in target.rglob('*')
        if '.git' not in path.parts and
        not any(directory in path.resolve().parents for directory in exclusions))
    for path in files[:MAX_FILES]:
        for rule, severity, pattern, note in PATH_RULES:
            if pattern.search(str(path)):
                findings.append(finding(rule, severity, path, None, note))
        if path.is_dir():
            continue
        scan_file(path, findings, root)
    return {'target': str(target), 'findings': findings, 'excluded_dirs': skipped}


def verdict_for(findings):
    severities = {item['severity'] for item in findings}
    if 'high' in severities:
        return 'DENY'
    return 'REVIEW' if 'medium' in severities else 'PASS'


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog='scan.py',
        description='Static read-only triage of agent skills. Never executes scanned content.',
        epilog='Exit codes: 0 PASS, 1 REVIEW, 2 DENY, 3 usage error. '
               'The scanner skips its own skill directory and copies of it, which hold IOC tables.')
    parser.add_argument('targets', nargs='+', metavar='PATH',
                        help='skill directory, SKILL.md, or tree to rescan')
    parser.add_argument('--json', action='store_true', help='machine-readable report')
    parser.add_argument('--details', action='store_true',
                        help='also print medium findings (default: critical only)')
    args = parser.parse_args(argv)

    targets = []
    for raw in args.targets:
        path = Path(raw).expanduser()
        if not path.exists():
            print(f'scan.py: {raw}: does not exist', file=sys.stderr)
            return USAGE_ERROR
        targets.append(path)

    exclusions = set()
    for target in targets:
        exclusions |= scanner_copies(target)
    reports = []
    excluded = []
    for target in targets:
        report = scan_target(target, exclusions)
        excluded.extend(report.pop('excluded_dirs', []))
        if report.get('excluded'):
            excluded.append(str(target))
            continue
        report['verdict'] = verdict_for(report['findings'])
        reports.append(report)

    if not reports and excluded:
        print('scan.py: only the scanner\'s own directory was given; nothing to check',
              file=sys.stderr)
        return USAGE_ERROR

    findings = [item for report in reports for item in report['findings']]
    verdict = 'DENY' if any(report['verdict'] == 'DENY' for report in reports) else (
        'REVIEW' if any(report['verdict'] == 'REVIEW' for report in reports) else 'PASS')
    payload = {'verdict': verdict, 'findings': findings,
               'targets': [{'target': report['target'], 'verdict': report['verdict'],
                            'findings': len(report['findings'])} for report in reports],
               'excluded': excluded}

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return EXIT_CODES[verdict]

    limit = len(findings) if args.details else 5
    shown = findings if args.details else [item for item in findings
                                           if item['severity'] == 'high']
    for report in reports:
        critical = sum(1 for item in report['findings'] if item['severity'] == 'high')
        minor = len(report['findings']) - critical
        print(f'{report["verdict"]:6}  {report["target"]}  '
              f'({critical} critical, {minor} minor)')
    for item in shown[:limit]:
        where = item['path'] + (f':{item["line"]}' if item.get('line') else '')
        print(f'  [{item["severity"]}] {item["rule"]}: {where}')
        print(f'      {item["note"]}')
        if item.get('sample'):
            print(f'      > {item["sample"]}')
    if len(shown) > limit:
        print(f'  ... {len(shown) - limit} more critical findings; rerun with --details')
    if not shown:
        hidden = len(findings)
        print('No critical indicators.' +
              (f' {hidden} minor hidden (--details).' if hidden else ''))
    elif not args.details:
        print('  minor findings hidden; rerun with --details')
    return EXIT_CODES[verdict]


if __name__ == '__main__':
    sys.exit(main())
