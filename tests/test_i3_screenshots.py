from pathlib import Path
import os, subprocess, tempfile
script=Path('scripts/executable_i3-screenshot').resolve()
assert script.is_file(), 'missing shared i3 screenshot helper'
assert os.access(script, os.X_OK), 'screenshot helper must be executable'
source=Path('dot_config/i3/config.tmpl').read_text()
lines=[x for x in source.splitlines() if x.startswith('bindsym ') and 'i3-screenshot ' in x]
assert 'bindsym Print --release exec --no-startup-id ~/scripts/i3-screenshot burst' in lines
assert len(lines)==4
assert 'for_window [class="^BurstPreview$"] move container to workspace $ws4' in source
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for name,body in {'maim':'printf "%s\\n" "$@" > "$HOME/maim-args"\n[ "$CANCEL" != 1 ] || exit 1\nfor arg; do last=$arg; done\nprintf PNG > "$last"','xclip':'for arg; do last=$arg; done\ncat "$last" > "$HOME/clipboard"','xdotool':'echo 123','date':'echo 2026-11-03_12:34:56'}.items():
        p=root/name;p.write_text('#!/bin/sh\n'+body+'\n');p.chmod(0o755)
    env={**os.environ,'HOME':tmp,'PATH':tmp+':'+os.environ['PATH']}
    image = root / 'shot with spaces.png'
    image.write_bytes(b'PNG')
    (root/'.local/bin').mkdir(parents=True)
    for name, body in {
        '.local/bin/burst': 'test "$*" = "shot --plain" || exit 1\n[ "$CANCEL" != 1 ] || exit 2\necho "saved $HOME/shot with spaces.png 30x40"',
        'i3-msg': 'echo "$*" >> "$HOME/actions"',
        'feh': 'echo "$*" >> "$HOME/actions"',
    }.items():
        path = root/name
        path.write_text('#!/bin/sh\n'+body+'\n')
        path.chmod(0o755)
    subprocess.run([script,'burst'],env=env,check=True)
    actions = root/'actions'
    expected = ['[class="^BurstPreview$"] kill', f'--class BurstPreview --image-bg black -Z {image}']
    assert actions.read_text().splitlines() == expected
    assert subprocess.run([script,'burst'],env={**env,'CANCEL':'1'}).returncode == 2
    assert actions.read_text().splitlines() == expected
    for mode in ['region','window']:
        for folder in [root/'Pictures/screenshots/desktop/unsorted',root/'tmp with spaces']:
            subprocess.run([str(script),mode,str(folder)],env=env,check=True)
            assert (folder/'screenshot-2026-11-03_12:34:56.png').read_bytes()==b'PNG'
            args=(root/'maim-args').read_text().splitlines()
            if mode=='region':
                assert '--shader=i3-dim' in args and '--highlight' in args, 'region selector must shade outside selection'
            else:
                assert '--shader=i3-dim' not in args
            assert (root/'clipboard').read_bytes()==b'PNG'
            (root/'clipboard').write_bytes(b'unchanged')
            result=subprocess.run([str(script),mode,str(folder)],env={**env,'CANCEL':'1'})
            assert result.returncode != 0
            assert (root/'clipboard').read_bytes()==b'unchanged'
    primary = root / 'Pictures/screenshots/desktop/unsorted/screenshot-2026-11-03_12:34:56.png'
    primary.unlink()
    subprocess.run([str(script), 'region'], env=env, check=True)
    assert primary.read_bytes() == b'PNG'

    blocked_home = root / 'unavailable-primary'
    blocked_home.mkdir()
    (blocked_home / 'Pictures').touch()
    blocked_env = {**env, 'HOME': str(blocked_home)}
    for mode in ['region', 'window']:
        screenshot = blocked_home / 'Screenshots/screenshot-2026-11-03_12:34:56.png'
        subprocess.run([str(script), mode], env=blocked_env, check=True)
        assert screenshot.read_bytes() == (blocked_home / 'clipboard').read_bytes() == b'PNG'
        screenshot.unlink()
    result = subprocess.run([str(script), 'region', str(blocked_home / 'Pictures/explicit')], env=blocked_env)
    assert result.returncode != 0
    assert not screenshot.exists(), 'an explicit destination must not silently fall back'
print('PASS: region/window preserve filenames, directories, clipboard and cancellation, with local fallback')
