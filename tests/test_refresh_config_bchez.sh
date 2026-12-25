#!/usr/bin/env bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 - "$repo_root" <<'PY'
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

repo = Path(sys.argv[1])
fish = shutil.which('fish')
assert fish, 'fish is required'
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    home = root / 'home'
    bin_dir = root / 'bin'
    legacy_bin = root / 'legacy-bin'
    bin_dir.mkdir()
    legacy_bin.mkdir()
    (home / '.config/fish').mkdir(parents=True)
    log = root / 'calls'
    abbr = home / '.config/fish/key_abbr.fish'
    abbr.write_text('echo sourced-shortcuts >>"$TEST_LOG"\n')
    fake_bchez = ('#!/bin/sh\n'
                  'printf "bchez:%s\\n" "$*" >>"$TEST_LOG"\n'
                  'printf "bchez-output\\n"\n'
                  'exit "${TEST_BCHEZ_EXIT:-0}"\n')
    fake_shortcuts = '#!/bin/sh\necho sync-shortcuts >>"$TEST_LOG"\n'
    (bin_dir / 'bchez').write_text(fake_bchez)
    (bin_dir / 'bchez').chmod(0o755)
    (bin_dir / 'sync-shortcuts').write_text(fake_shortcuts)
    (bin_dir / 'sync-shortcuts').chmod(0o755)
    (legacy_bin / 'sync-shortcuts').write_text(fake_shortcuts)
    (legacy_bin / 'sync-shortcuts').chmod(0o755)
    base = dict(os.environ, HOME=str(home), TEST_LOG=str(log),
                XDG_STATE_HOME=str(home / '.local/state'))
    def run(args='', prefix='', path=None, **extra):
        log.write_text('')
        command = ("set -p fish_function_path '" + str(repo / 'dot_config/fish/functions') + "'; "
                   + prefix + 'refresh-config ' + args)
        return subprocess.run([fish, '--no-config', '-c', command],
                              env=dict(base, PATH=path or f'{bin_dir}:{os.environ["PATH"]}', **extra),
                              capture_output=True, text=True)
    def calls():
        return log.read_text().splitlines()

    # bchez runs by default, fresh shortcuts are not regenerated.
    fresh = run()
    assert fresh.returncode == 0, fresh
    assert '✅ REFRESH COMPLETE' in fresh.stdout, fresh.stdout
    assert 'bchez-output' in fresh.stdout, fresh.stdout
    assert calls() == ['bchez:', 'sourced-shortcuts'], calls()
    assert 'sync-shortcuts' not in calls()

    # A newer key file regenerates shortcuts before sourcing them.
    (home / 'aliases').mkdir()
    (home / 'aliases/key_dirs').write_text('zz /tmp/fixture\n')
    stale_input = run()
    assert stale_input.returncode == 0, stale_input.stderr
    assert calls() == ['bchez:', 'sync-shortcuts', 'sourced-shortcuts'], calls()

    # A newer shortcut script regenerates shortcuts too.
    (home / 'scripts').mkdir()
    script = home / 'scripts/sync-shortcuts'
    script.write_text('#!/bin/sh\nexit 0\n')
    stale_script = run()
    assert stale_script.returncode == 0, stale_script.stderr
    assert calls() == ['bchez:', 'sync-shortcuts', 'sourced-shortcuts'], calls()

    # Exit 3 continues: the warning was already printed by bchez.
    settled = run(TEST_BCHEZ_EXIT='3')
    assert settled.returncode == 0, settled.stderr
    assert '✅ REFRESH COMPLETE' in settled.stdout, settled.stdout

    for failure in ('1', '2'):
        stopped = run(TEST_BCHEZ_EXIT=failure)
        assert stopped.returncode == int(failure), (failure, stopped)
        assert 'REFRESH COMPLETE' not in stopped.stdout, stopped.stdout
        assert 'sourced-shortcuts' not in calls()

    # Dry run and help stop after bchez; no shortcuts work and no completion line.
    for flag in ('--dry-run', '--help'):
        stopped_flag = run(flag)
        assert stopped_flag.returncode == 0, stopped_flag.stderr
        assert calls() == [f'bchez:{flag}'], calls()
        assert 'REFRESH COMPLETE' not in stopped_flag.stdout, stopped_flag.stdout
        assert 'sourced-shortcuts' not in calls()

    # --chezmoi as the first argument delegates, with one line, and never runs bchez.
    legacy_prefix = 'function refresh-config-chezmoi; echo "chezmoi-path:$argv" >>"$TEST_LOG"; end; '
    delegated = run('--chezmoi', prefix=legacy_prefix)
    assert delegated.returncode == 0, delegated.stderr
    assert calls() == ['chezmoi-path:'], calls()
    assert len(delegated.stderr.splitlines()) == 1, delegated.stderr
    assert 'chezmoi' in delegated.stderr.lower(), delegated.stderr

    # The chezmoi path takes no arguments, so a dry run must be refused, not run for real.
    for refused in (run('--chezmoi --dry-run', prefix=legacy_prefix),
                    run('--dry-run', prefix=legacy_prefix, path=f'{legacy_bin}:/usr/bin:/bin')):
        assert refused.returncode == 2, refused
        assert calls() == [], calls()

    # No bchez on PATH delegates to the chezmoi helper, with one line.
    no_bchez = run(prefix=legacy_prefix, path=f'{legacy_bin}:/usr/bin:/bin')
    assert no_bchez.returncode == 0, no_bchez.stderr
    assert calls() == ['chezmoi-path:'], calls()
    assert len(no_bchez.stderr.splitlines()) == 1, no_bchez.stderr
    assert 'bchez' in no_bchez.stderr.lower() and 'chezmoi' in no_bchez.stderr.lower(), no_bchez.stderr

    # Plain output stays ASCII.
    plain = run(CLI_PLAIN='1')
    assert plain.returncode == 0, plain.stderr
    assert plain.stdout.isascii() and plain.stderr.isascii(), plain

print('✅ bchez refresh wrapper delegation, exit codes, shortcut staleness and plain output verified.')
PY
