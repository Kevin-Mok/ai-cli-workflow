#!/usr/bin/env bash
# Inspect a local Codex thread lock. Example: fix-codex-resume.sh UUID --json
# The permanent-fix runner invokes Bash. Python provides pidfd and flock support.
set -eu
command -v python3 >/dev/null || { echo 'Install Python 3.10+ for this Linux check.' >&2; exit 3; }
if [ "$#" -eq 0 ] && [ -n "${CODEX_RESUME_THREAD:-}" ]; then
    set -- "$CODEX_RESUME_THREAD"
    if [ -n "${CODEX_RESUME_RELEASE_PID:-}" ]; then
        set -- "$@" --release "$CODEX_RESUME_RELEASE_PID"
    fi
fi
exec python3 -I - "$@" <<'PY'
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import select
import signal
import stat
import sys

parser = argparse.ArgumentParser(
    prog='fix-codex-resume.sh', allow_abbrev=False,
    description='Inspect one local Codex thread. Default is read-only.',
    epilog='Example: fix-codex-resume.sh UUID --release PID --dry-run. '
           'With no arguments the registry uses CODEX_RESUME_THREAD and optional CODEX_RESUME_RELEASE_PID.')
parser.add_argument('thread', help='exact thread UUID')
parser.add_argument('--release', type=int, metavar='PID',
                    help='interrupt this older codex exec only for a newer matching codex resume')
parser.add_argument('--dry-run', action='store_true', help='validate without sending signals')
mode = parser.add_mutually_exclusive_group()
mode.add_argument('--plain', action='store_true', help='ASCII output')
mode.add_argument('--json', action='store_true', help='structured output')
mode.add_argument('--quiet', action='store_true', help='suppress success messages')
args = parser.parse_args()
if not re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}', args.thread):
    parser.error('expected a lowercase thread UUID')
if args.release is not None and not 1 < args.release < 2**31:
    parser.error('invalid owner PID')
home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
lock = home / 'thread-writer-locks' / (args.thread + '.lock')


def report(state, message, pid=None):
    error = state == 'refused'
    if args.json:
        print(json.dumps(dict(state=state, owner=pid, message=message)))
    elif error or not args.quiet:
        icon = '⚠️' if error else '🔎'
        print(('' if args.plain else icon + ' ') + message, file=sys.stderr if error else sys.stdout)
    raise SystemExit(3 if error else 0)


def owner():
    # File existence alone cannot identify a live writer. Never unlink or create it.
    try:
        fd = os.open(lock, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
            report('refused', 'Expected a user-owned, regular thread lock.')
        try:
            fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
            return None
        except BlockingIOError:
            pass
        key = f'{os.major(info.st_dev):02x}:{os.minor(info.st_dev):02x}:{info.st_ino}'
        for line in Path('/proc/locks').read_text().splitlines():
            fields = line.split()
            if fields[1:4] == ['FLOCK', 'ADVISORY', 'WRITE'] and fields[5] == key:
                return int(fields[4])
        report('refused', 'Busy lock with no identifiable writer. Recheck on its host.')


def process(pid):
    proc = Path('/proc') / str(pid)
    if proc.stat().st_uid != os.getuid() or (proc / 'exe').readlink().name != 'codex':
        return None
    # Only read the command and its first argument. Never print prompts or flags.
    with (proc / 'cmdline').open('rb') as command:
        argv = command.read(4096).split(b'\0')
    ticks = int((proc / 'stat').read_text().rpartition(') ')[2].split()[19])
    return argv[1:3], ticks


def newer_resume(start):
    for item in Path('/proc').iterdir():
        if not item.name.isdecimal():
            continue
        try:
            candidate = process(item.name)
        except OSError:
            continue
        if candidate and candidate[0] == [b'resume', args.thread.encode()] and candidate[1] > start:
            return True
    return False


def main():
    pid = owner()
    if pid is None:
        report('free', 'No active writer detected. Resume the thread or press R to retry.')
    if args.release is None:
        current = process(pid)
        if current and current[0][:1] == [b'exec']:
            report('busy', f'PID {pid} owns this thread via codex exec. Wait or request an explicit handoff.', pid)
        report('protected', f'PID {pid} owns this thread. Keep it running and use the owning app.', pid)
    if pid != args.release:
        report('refused', 'The requested PID does not own this lock.', pid)
    if not hasattr(os, 'pidfd_open') or not hasattr(signal, 'pidfd_send_signal'):
        report('refused', 'Release requires Linux pidfd support and Python 3.10+.', pid)
    # Pin the process before checking its identity. Recheck before escalation.
    target = os.pidfd_open(pid)
    for sig in (signal.SIGINT, signal.SIGTERM):
        current = process(pid)
        if not current or current[0][:1] != [b'exec']:
            report('refused', 'Only a dedicated codex exec may be interrupted. Leave shared servers running.', pid)
        if not newer_resume(current[1]):
            report('refused', 'No newer codex resume for this exact UUID. Leave the current writer running.', pid)
        if owner() != pid:
            report('refused', 'Writer changed. Inspect the thread again.')
        if args.dry_run:
            report('preview', f'Would interrupt codex exec PID {pid}. The newer resume would remain open.', pid)
        signal.pidfd_send_signal(target, sig)
        for _ in range(5):
            if select.select([target], [], [], 1)[0] or owner() != pid:
                break
            if not (args.quiet or args.json):
                print(f'Waiting for PID {pid} to release the thread...', file=sys.stderr)
        if owner() != pid:
            report('released', f'PID {pid} released the thread. Press R in the waiting terminal and verify the prompt.')
    report('refused', 'Writer still active. Inspect it manually. No forced kill attempted.', pid)


try:
    main()
except OSError as error:
    report('refused', f'Cannot verify the local thread ({error.strerror}). Inspect the owner manually.')
PY
