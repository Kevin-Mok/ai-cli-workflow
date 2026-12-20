#!/usr/bin/env python3
"""Live check: verify `tea` has at least one valid Gitea login.

Usage:
  python3 tests/check_gitea_login_live.py [--login NAME] [--tea BIN] [--json]

Examples:
  python3 tests/check_gitea_login_live.py
  python3 tests/check_gitea_login_live.py --login gitea
"""
import argparse
import json
import shutil
import subprocess
import sys


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description='Verify the Gitea CLI (`tea`) has a valid authenticated login.'
    )
    parser.add_argument('--login', help='Check only this named Gitea login.')
    parser.add_argument(
        '--tea',
        default='tea',
        help='Path or command name for the tea binary (default: tea).',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Print the result as JSON instead of a summary line.',
    )
    args = parser.parse_args(argv)
    tea_bin = shutil.which(args.tea)
    if not tea_bin:
        parser.error(f'tea CLI not found: {args.tea}')
    args.tea = tea_bin
    return args


def is_valid(entry):
    value = entry.get('valid')
    return value is True or (isinstance(value, str) and value.lower() == 'true')


def main(argv=None):
    args = parse_args(argv)
    command = [args.tea, 'logins', 'status', '--output', 'json']
    if args.login:
        command.append(args.login)
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()
        print(f'Gitea login check FAILED: {message}', file=sys.stderr)
        return 1
    try:
        logins = json.loads(result.stdout or '[]')
    except json.JSONDecodeError as error:
        print(f'Gitea login check FAILED: invalid status JSON: {error}', file=sys.stderr)
        return 1
    if isinstance(logins, dict):
        logins = [logins]
    if not isinstance(logins, list):
        print('Gitea login check FAILED: unexpected status payload', file=sys.stderr)
        return 1
    if args.login:
        logins = [entry for entry in logins if entry.get('name') == args.login]
    valid = [entry for entry in logins if is_valid(entry)]
    if not valid:
        names = ', '.join(str(entry.get('name', '?')) for entry in logins) or 'none'
        print(
            f'Gitea login check FAILED: no valid login found (configured: {names})',
            file=sys.stderr,
        )
        return 1
    report = {
        'result': 'PASS',
        'tea': args.tea,
        'logins': [
            {
                'name': entry.get('name'),
                'url': entry.get('url'),
                'user': entry.get('user'),
                'auth_method': entry.get('auth_method'),
                'default': entry.get('default'),
            }
            for entry in valid
        ],
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for entry in report['logins']:
            print(f"OK: {entry['name']} ({entry['url']}) logged in as {entry['user']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
