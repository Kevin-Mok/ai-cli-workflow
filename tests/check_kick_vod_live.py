#!/usr/bin/env python3
"""Opt-in network test: sample-download a real VOD and verify all media."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    channel = sys.argv[1] if len(sys.argv) > 1 else 'xqc'
    index = sys.argv[2] if len(sys.argv) > 2 else '1'
    for dependency in ('yt-dlp', 'ffmpeg', 'ffprobe'):
        if not shutil.which(dependency):
            raise RuntimeError(f'missing dependency: {dependency}')
    output = Path(tempfile.mkdtemp(prefix='kick-vod-live-'))
    print(f'Artifacts retained in {output}', flush=True)
    script = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_kick-vod'
    result = subprocess.run([str(script), channel, '--index', index, '--sample', '60',
                             '-o', str(output)], capture_output=True, text=True, timeout=900)
    if result.stderr:
        print(result.stderr, file=sys.stderr, end='')
    if result.returncode:
        raise RuntimeError(f'download exited {result.returncode}; media verification not run')
    lines = result.stdout.strip().splitlines()
    if len(lines) != 1:
        raise RuntimeError(f'expected exactly one artifact path on stdout, got {len(lines)}')
    media = Path(lines[0])
    if not media.is_file() or media.stat().st_size == 0:
        raise RuntimeError('missing or empty media')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                            '-of', 'json', str(media)], capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout)
    kinds = {stream['codec_type'] for stream in info['streams']}
    if not {'audio', 'video'} <= kinds:
        raise RuntimeError(f'missing audio/video streams: {kinds}')
    duration = float(info['format']['duration'])
    if not math.isfinite(duration) or not 45 <= duration <= 90:
        raise RuntimeError(f'unexpected sample duration: {duration}')
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-i', str(media),
                    '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'],
                   check=True, timeout=900)
    video = next(stream for stream in info['streams'] if stream['codec_type'] == 'video')
    print(json.dumps({'result': 'PASS', 'path': str(media), 'bytes': media.stat().st_size,
                      'duration': duration, 'resolution': f"{video['width']}x{video['height']}",
                      'fps': video['r_frame_rate'], 'streams': sorted(kinds),
                      'full_decode': 'passed'}, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        print(f'Live verification FAILED: {error}', file=sys.stderr)
        sys.exit(1)
