#!/usr/bin/env python3
"""Serve a local web app so a phone on the same tailnet can open it.

Why: a preview that binds 127.0.0.1 is invisible to the phone. This script
detects the app type, picks a free port, binds the wildcard address, and prints
the Tailscale URL to open on the phone.

Usage:
  preview.py                       # detect and run in the current directory
  preview.py --dry-run             # print the plan, start nothing
  preview.py --port 9000 --dir dist
  preview.py --tailscale-serve     # also proxy as https://<host>.<tailnet>.ts.net
  preview.py --mode dev --json

Modes: auto (default), static, dev, http (python -m http.server), docker.
Environment overrides: PREVIEW_PORT, PREVIEW_HOST, PREVIEW_START_PORT.
Exit codes: 0 ok, 2 usage/validation error, 1 runtime failure.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import shlex
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DEFAULT_HOST = '0.0.0.0'
DEFAULT_START_PORT = 8080
PORT_SCAN_LIMIT = 100
READY_TIMEOUT_SECONDS = 20
COMPOSE_FILES = ('compose.yaml', 'compose.yml', 'docker-compose.yaml', 'docker-compose.yml')


def run(command: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, **kwargs)


def have(binary: str) -> bool:
    return shutil.which(binary) is not None


def tailnet_ip() -> str | None:
    if not have('tailscale'):
        return None
    result = run(['tailscale', 'ip', '-4'])
    if result.returncode != 0:
        return None
    for line in result.stdout.splitlines():
        candidate = line.strip()
        if candidate:
            return candidate
    return None


def tailnet_dns_name() -> str | None:
    if not have('tailscale'):
        return None
    result = run(['tailscale', 'status', '--json'])
    if result.returncode != 0:
        return None
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None
    name = str(payload.get('Self', {}).get('DNSName', '')).rstrip('.')
    return name or None


def port_free(port: int, host: str) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
        except OSError:
            return False
    return True


def pick_port(start: int, host: str) -> int:
    for port in range(start, start + PORT_SCAN_LIMIT):
        if port_free(port, host):
            return port
    raise RuntimeError(f'no free port in {start}-{start + PORT_SCAN_LIMIT - 1}; pass --port')


def package_manager(root: Path) -> str:
    for lockfile, manager in (('pnpm-lock.yaml', 'pnpm'), ('yarn.lock', 'yarn'),
                              ('bun.lockb', 'bun'), ('bun.lock', 'bun')):
        if (root / lockfile).is_file():
            return manager
    return 'npm'


def dev_info(root: Path) -> dict:
    """Classify the package.json dev script: next, vite, astro or generic."""
    package = root / 'package.json'
    if not package.is_file():
        return {'framework': 'none', 'dev_args': [], 'why': 'no package.json'}
    try:
        dev_script = str(json.loads(package.read_text()).get('scripts', {}).get('dev', ''))
    except (OSError, json.JSONDecodeError):
        dev_script = ''
    if not dev_script:
        return {'framework': 'none', 'dev_args': [], 'why': 'package.json has no dev script'}
    lowered = dev_script.lower()
    if 'next' in lowered:
        return {'framework': 'next', 'dev_args': ['-H', 'HOST', '-p', 'PORT'],
                'why': 'next dev script'}
    if 'vite' in lowered:
        return {'framework': 'vite', 'dev_args': ['--host', 'HOST', '--port', 'PORT'],
                'why': 'vite dev script'}
    if 'astro' in lowered:
        return {'framework': 'astro', 'dev_args': ['--host', 'HOST', '--port', 'PORT'],
                'why': 'astro dev script'}
    return {'framework': 'generic', 'dev_args': [],
            'why': f'dev script "{dev_script}" (host flags unknown; HOST/PORT env passed)'}


def docker_info(root: Path) -> dict | None:
    """Infer the container port from a Dockerfile EXPOSE or a compose ports entry."""
    dockerfile = root / 'Dockerfile'
    compose = next(((root / name) for name in COMPOSE_FILES if (root / name).is_file()), None)
    if not dockerfile.is_file() and compose is None:
        return None
    container_port = None
    if dockerfile.is_file():
        for line in dockerfile.read_text(errors='ignore').splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and parts[0].upper() == 'EXPOSE':
                token = parts[1].split('/')[0]
                if token.isdigit():
                    container_port = int(token)
                    break
    if container_port is None and compose is not None:
        match = re.search(r'(?:^|\s)-\s*"?(\d+):(\d+)"?', compose.read_text(errors='ignore'))
        if match:
            container_port = int(match.group(2))
    return {'container_port': container_port, 'compose': str(compose) if compose else None}


def detect(root: Path) -> dict:
    """Return {'mode', 'dir', 'dev_args', 'framework', 'why'}."""
    package = root / 'package.json'
    if (root / 'out' / 'index.html').is_file():
        return {'mode': 'static', 'dir': 'out', 'why': 'Next.js static export found in out/'}
    if (root / 'dist' / 'index.html').is_file():
        return {'mode': 'static', 'dir': 'dist', 'why': 'built site found in dist/'}
    if (root / 'index.html').is_file() and not package.is_file():
        return {'mode': 'static', 'dir': '.', 'why': 'standalone index.html found'}
    if not package.is_file():
        if (root / 'index.html').is_file():
            return {'mode': 'static', 'dir': '.', 'why': 'standalone index.html found'}
        if docker_info(root):
            return {'mode': 'docker', 'dir': '.',
                    'why': 'Dockerfile/compose found; map a host port to the container port'}
        return {'mode': 'http', 'dir': '.', 'why': 'no app marker; serving the directory'}
    info = dev_info(root)
    if info['framework'] == 'none':
        if (root / 'index.html').is_file():
            return {'mode': 'static', 'dir': '.', 'why': 'index.html with no dev script'}
        if docker_info(root):
            return {'mode': 'docker', 'dir': '.',
                    'why': 'Dockerfile/compose found; map a host port to the container port'}
        return {'mode': 'http', 'dir': '.', 'why': info['why']}
    return {'mode': 'dev', 'dir': '.', **info}


def dev_command(root: Path, port: int, host: str) -> tuple[list[str], dict]:
    manager = package_manager(root)
    extra = []
    marker = {'HOST': host, 'PORT': str(port)}
    for value in dev_info(root)['dev_args']:
        extra.append(marker.get(value, value))
    command = [manager, 'run', 'dev'] + (['--'] + extra if extra else [])
    env = os.environ.copy()
    env.update({'HOST': host, 'PORT': str(port), 'BROWSER': 'none'})
    return command, env


def wait_ready(port: int, timeout: int = READY_TIMEOUT_SECONDS) -> bool:
    deadline = time.time() + timeout
    url = f'http://127.0.0.1:{port}/'
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                return 200 <= response.status < 500
        except Exception:
            time.sleep(0.5)
    return False


def emit(*lines: str) -> None:
    """Print user-facing lines immediately, even when stdout is a pipe."""
    for line in lines:
        print(line, flush=True)


def serve_static(directory: Path, host: str, port: int, quiet: bool) -> ThreadingHTTPServer:
    handler_cls = SimpleHTTPRequestHandler
    if quiet:
        handler_cls.log_message = lambda *args, **kwargs: None

    def handler(*args, **kwargs):
        return handler_cls(*args, directory=str(directory), **kwargs)

    server = ThreadingHTTPServer((host, port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def firewall_hint(port: int) -> str | None:
    if not have('ufw'):
        return None
    result = run(['ufw', 'status'])
    if result.returncode != 0 or 'Status: active' not in result.stdout:
        return None
    if f'{port}' in result.stdout and 'tailscale0' in result.stdout:
        return None
    return (f'ufw is active and may block port {port} on tailscale0; '
            f'allow it with: sudo ufw allow in on tailscale0 to any port {port}')


def serve_https(port: int) -> tuple[str | None, str]:
    if not have('tailscale'):
        raise RuntimeError('tailscale is not installed')
    result = run(['tailscale', 'serve', '--bg', str(port)])
    if result.returncode != 0:
        raise RuntimeError(f'tailscale serve failed: {result.stderr.strip() or result.stdout.strip()}')
    dns = tailnet_dns_name()
    return (f'https://{dns}' if dns else None), result.stdout.strip()


def clean_exit_on_signals() -> None:
    """Turn SIGTERM/SIGHUP into SystemExit so finally blocks stop the app child."""
    def handler(signum, frame):
        raise SystemExit(0)
    for name in ('SIGTERM', 'SIGHUP'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), handler)


def runner_command(spec: str, port: int, host: str) -> tuple[list[str], dict]:
    parts = shlex.split(spec)
    if not parts:
        raise ValueError('runner command is empty')
    env = os.environ.copy()
    env.update({'HOST': host, 'PORT': str(port), 'BROWSER': 'none'})
    return parts, env


def parse_port(value: str) -> int:
    try:
        port = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f'port must be a number, got {value!r}')
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError(f'port must be 1-65535, got {port}')
    return port


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Serve a local web app to a phone over Tailscale.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Examples:\n  preview.py --dry-run\n  preview.py --port 9000\n'
               '  preview.py --tailscale-serve\n  preview.py --mode static --dir out\n'
               '  preview.py --runner "node scripts/serve-static.mjs"')
    parser.add_argument('--port', type=parse_port, default=int(os.environ.get('PREVIEW_PORT', 0)),
                        help='port to use (default: first free from PREVIEW_START_PORT or 8080)')
    parser.add_argument('--host', default=os.environ.get('PREVIEW_HOST', DEFAULT_HOST),
                        help=f'bind address (default: {DEFAULT_HOST})')
    parser.add_argument('--start-port', type=parse_port,
                        default=int(os.environ.get('PREVIEW_START_PORT', DEFAULT_START_PORT)),
                        help=f'first port to try when --port is unset (default: {DEFAULT_START_PORT})')
    parser.add_argument('--dir', type=Path, default=Path.cwd(), help='project directory (default: cwd)')
    parser.add_argument('--mode', choices=['auto', 'static', 'dev', 'http', 'docker', 'runner'],
                        default='auto')
    parser.add_argument('--runner',
                        help='command that starts the app, e.g. "node scripts/serve-static.mjs"; '
                             'HOST and PORT are set for it')
    parser.add_argument('--tailscale-serve', action='store_true',
                        help='also proxy over tailnet HTTPS with tailscale serve')
    parser.add_argument('--dry-run', action='store_true', help='print the plan without starting anything')
    parser.add_argument('--json', action='store_true', help='machine-readable output')
    parser.add_argument('--quiet', action='store_true', help='suppress request logs')
    parser.add_argument('--plain', action='store_true', help='ASCII output without decoration')
    args = parser.parse_args(argv)

    clean_exit_on_signals()

    root = args.dir.expanduser().resolve()
    if not root.is_dir():
        print(f'preview: --dir is not a directory: {root}', file=sys.stderr)
        return 2

    detected = detect(root)
    mode = args.mode if args.mode != 'auto' else detected['mode']
    if args.runner:
        mode = 'runner'
    if mode == 'dev' and detected['mode'] != 'dev':
        info = dev_info(root)
        detected = {'mode': 'dev', 'dir': '.', **info}
    directory = root / detected['dir'] if mode == 'static' else root

    docker = docker_info(root) if mode == 'docker' else None
    if mode == 'docker' and docker is None:
        print('preview: --mode docker needs a Dockerfile or compose file', file=sys.stderr)
        return 2

    port = args.port or pick_port(args.start_port, args.host)
    if not port_free(port, args.host):
        print(f'preview: port {port} on {args.host} is already in use; omit --port or choose another',
              file=sys.stderr)
        return 2

    tailnet = tailnet_ip()
    local_url = f'http://127.0.0.1:{port}'
    phone_url = f'http://{tailnet}:{port}' if tailnet else None

    if mode == 'runner':
        if not args.runner:
            print('preview: --mode runner needs --runner "<command>"', file=sys.stderr)
            return 2
        try:
            command, env = runner_command(args.runner, port, args.host)
        except ValueError as error:
            print(f'preview: {error}', file=sys.stderr)
            return 2
        detected = {'mode': 'runner', 'dir': '.', 'why': f'custom runner: {args.runner}'}
    elif mode == 'docker':
        target = str(docker['container_port']) if docker['container_port'] else 'CONTAINER_PORT'
        command = ['docker', 'run', '--rm', '-p', f'{args.host}:{port}:{target}', 'IMAGE']
        env = {}
    elif mode in ('dev', 'static', 'http'):
        if mode == 'static':
            command = ['static', str(directory)]
            env = {}
        elif mode == 'http':
            command = ['python3', '-m', 'http.server', str(port), '--bind', args.host, '--directory', str(root)]
            env = {}
        else:
            if dev_info(root)['framework'] == 'none':
                print('preview: --mode dev needs a package.json dev script; use --mode static or http',
                      file=sys.stderr)
                return 2
            command, env = dev_command(root, port, args.host)
    else:
        print(f'preview: unsupported mode: {mode}', file=sys.stderr)
        return 2

    plan = {'mode': mode, 'dir': str(directory), 'host': args.host, 'port': port,
            'local_url': local_url, 'tailnet_ip': tailnet, 'phone_url': phone_url,
            'command': command if isinstance(command, list) else command,
            'why': detected['why']}

    if args.dry_run:
        if args.json:
            emit(json.dumps(plan, indent=2))
        else:
            emit('Preview plan (dry run)',
                 f'  mode     {mode} ({detected["why"]})',
                 f'  dir      {directory}',
                 f'  bind     {args.host}:{port}',
                 f'  command  {" ".join(command) if isinstance(command, list) else command}',
                 f'  local    {local_url}',
                 f'  phone    {phone_url or "unavailable (tailscale not connected)"}')
        return 0

    if not tailnet:
        print('preview: warning: no Tailscale IPv4 found; the phone will not reach this server',
              file=sys.stderr)
    if mode == 'docker':
        if args.json:
            emit(json.dumps(plan, indent=2))
        else:
            emit('Docker mode: build the image, then map the host port so the tailnet reaches it',
                 f'  {" ".join(command)}',
                 *([f'  compose  docker compose up -d ({docker["compose"]})'] if docker['compose'] else []),
                 *([f'  phone    {phone_url}'] if phone_url else []))
        return 0

    hint = firewall_hint(port)
    if hint:
        print(f'preview: note: {hint}', file=sys.stderr)

    server = None
    process = None
    try:
        if mode == 'static':
            server = serve_static(directory, args.host, port, args.quiet)
        else:
            # --json keeps stdout machine-readable; the app's own logs move to stderr.
            process = subprocess.Popen(
                command, cwd=root, env=env,
                stdout=subprocess.DEVNULL if args.json else None)
        ready = wait_ready(port)
        https_url, serve_output = (None, '')
        if args.tailscale_serve:
            https_url, serve_output = serve_https(port)
        if args.json:
            plan.update({'ready': ready, 'https_url': https_url, 'serve_output': serve_output})
            emit(json.dumps(plan, indent=2))
        else:
            emit(f'Preview ready ({mode}: {detected["why"]})' if ready
                 else f'Preview started, not answering yet ({mode}: {detected["why"]})',
                 f'  local  {local_url}',
                 *([f'  phone  {phone_url}'] if phone_url else []),
                 *([f'  https  {https_url}'] if https_url else []),
                 *([f'  serve  {serve_output}'] if serve_output else []),
                 '  stop   ctrl-c')
        if server is not None:
            try:
                while True:
                    time.sleep(3600)
            except KeyboardInterrupt:
                pass
        else:
            process.wait()
            return process.returncode or 0
        return 0
    except KeyboardInterrupt:
        return 0
    except RuntimeError as error:
        print(f'preview: {error}', file=sys.stderr)
        return 1
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == '__main__':
    raise SystemExit(main())
