"""Exercise obs-extract with stub ffmpeg/ffprobe/whisper binaries."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

COMMAND = Path(__file__).resolve().parents[1] / "scripts/executable_obs-extract"


def stub(bindir, name, body):
    path = bindir / name
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(0o755)
    return path


class ObsExtractTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        stub(self.bin, "ffmpeg", 'for last; do :; done; printf mp3 > "$last"\n')
        stub(self.bin, "ffprobe", 'echo 12.5\n')
        stub(self.bin, "whisper", '''
input="$1"; out=''
while [ $# -gt 0 ]; do
  case "$1" in
    --output_dir) out="$2"; shift 2 ;;
    *) shift ;;
  esac
done
case "$(basename "$input")" in
  fail*) exit 3 ;;
  oom*) echo "CUDA out of memory. Tried to allocate 20 MiB" >&2; exit 1 ;;
esac
name=$(basename "$input"); name="${name%.*}"
printf '1\\n00:00:00,000 --> 00:00:01,000\\nhi\\n' > "$out/$name.srt"
''')
        self.inp = self.root / "in"
        self.inp.mkdir()
        (self.inp / "clip one.mp4").write_bytes(b"x")
        (self.inp / "clip two.mp4").write_bytes(b"x")
        self.out = self.root / "out"
        self.env = os.environ | {"PATH": f"{self.bin}:{os.environ['PATH']}"}

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(COMMAND), *args],
            capture_output=True, text=True, env=self.env,
        )

    def test_help_uses_typed_name(self):
        proc = self.run_cli("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("obs-extract", proc.stdout)

    def test_unknown_flag_is_usage_error(self):
        proc = self.run_cli(str(self.inp), "--nope")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--nope", proc.stderr)

    def test_missing_input_is_usage_error(self):
        proc = self.run_cli(str(self.root / "absent"))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("absent", proc.stderr)

    def test_empty_directory_is_usage_error(self):
        empty = self.root / "empty"
        empty.mkdir()
        proc = self.run_cli(str(empty))
        self.assertEqual(proc.returncode, 2)

    def test_extracts_audio_and_subtitles(self):
        proc = self.run_cli(str(self.inp), "--out", str(self.out), "--device", "cpu",
                            "--jobs", "2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()),
                         ["clip one.mp3", "clip one.srt", "clip two.mp3", "clip two.srt"])
        self.assertIn("hi", (self.out / "clip one.srt").read_text())

    def test_rerun_skips_existing_outputs(self):
        self.run_cli(str(self.inp), "--out", str(self.out), "--device", "cpu")
        proc = self.run_cli(str(self.inp), "--out", str(self.out), "--device", "cpu",
                            "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["processed"], 0)

    def test_dry_run_writes_nothing(self):
        proc = self.run_cli(str(self.inp), "--out", str(self.out), "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(self.out.exists())
        self.assertIn("ffmpeg", proc.stdout)

    def test_plain_has_no_glyphs_and_json_parses(self):
        plain = self.run_cli(str(self.inp), "--out", str(self.out), "--device", "cpu",
                             "--audio-only", "--plain", "--overwrite")
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertTrue(plain.stdout.isascii(), plain.stdout)
        machine = self.run_cli(str(self.inp), "--out", str(self.out), "--device", "cpu",
                               "--subtitles-only", "--json", "--overwrite")
        self.assertEqual(machine.returncode, 0, machine.stderr)
        summary = json.loads(machine.stdout)
        self.assertEqual(summary["total"], 2)

    def test_failure_exits_3(self):
        bad = self.inp / "fail clip.mp4"
        bad.write_bytes(b"x")
        proc = self.run_cli(str(bad), "--out", str(self.out), "--device", "cpu",
                            "--subtitles-only")
        self.assertEqual(proc.returncode, 3)
        self.assertIn("failed", proc.stderr)

    def test_cuda_oom_prints_hint(self):
        bad = self.inp / "oom clip.mp4"
        bad.write_bytes(b"x")
        proc = self.run_cli(str(bad), "--out", str(self.out), "--device", "cuda",
                            "--subtitles-only")
        self.assertEqual(proc.returncode, 3)
        self.assertIn("hint: GPU is full", proc.stderr)


if __name__ == "__main__":
    unittest.main()
