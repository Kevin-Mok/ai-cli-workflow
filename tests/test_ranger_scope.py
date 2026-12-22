from pathlib import Path
import os
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ROOT / 'dot_config/ranger/executable_scope.sh'

TEXT_CASES = {
    'sample.json': '{"a": 1}\n',
    'sample.js': 'const a = 1;\n',
    'sample.txt': 'plain text\n',
    'sample.py': 'answer = 42\n',
}


def tiny_png() -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack('>I', len(data))
            + kind
            + data
            + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    header = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
    pixels = zlib.compress(b'\xff\x00\x00')
    return (
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', header)
        + chunk(b'IDAT', pixels)
        + chunk(b'IEND', b'')
    )


class RangerScopeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cache = Path(self.tmp.name) / 'cache'
        self.env = {**os.environ, 'TERM': 'xterm-kitty'}

    def run_scope(self, path: Path, image_enabled: str):
        return subprocess.run(
            [
                'bash',
                str(SCOPE),
                str(path),
                '80',
                '40',
                str(self.cache),
                image_enabled,
            ],
            capture_output=True,
            text=True,
            env=self.env,
            check=False,
        )

    def test_text_files_preview_with_colour(self):
        for name, content in TEXT_CASES.items():
            with self.subTest(name=name):
                path = Path(self.tmp.name) / name
                path.write_text(content, encoding='utf-8')
                result = self.run_scope(path, 'False')
                self.assertEqual(
                    result.returncode,
                    5,
                    f'{name} exited {result.returncode}: {result.stderr.strip()}',
                )
                self.assertIn('\x1b', result.stdout, f'{name} printed no ANSI colour')

    def test_image_flag_previews_png_directly(self):
        path = Path(self.tmp.name) / 'pixel.png'
        path.write_bytes(tiny_png())
        result = self.run_scope(path, 'True')
        self.assertEqual(
            result.returncode,
            7,
            f'png exited {result.returncode}: {result.stderr.strip()}',
        )


if __name__ == '__main__':
    unittest.main()
