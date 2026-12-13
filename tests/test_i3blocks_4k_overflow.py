#!/usr/bin/env python3
"""Exercise the desktop bar configs through the installed i3blocks scheduler."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FourKOverflow(unittest.TestCase):
    def status_blocks(self, config):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config_path = home / "i3blocks.conf"
            config_path.write_text(config)
            scripts = home / ".config/i3blocks/scripts"
            scripts.mkdir(parents=True)
            for name, output in {
                "volume": "🔉75%\n🔉75\n#ffffff\n",
                "now_playing_mpris": "Artist - Long song\nArtist - Long song\n#abcdef\n",
                "redshift": "🌡️ 4500 K\n🌡️ 4500 K\n#cbe4ff\n",
                "calendar": "📅Sat 11/28 12:34\n12:34\n#ffffff\n",
                "dnd": "🔔Notis\n🔔\n",
            }.items():
                script = scripts / name
                script.write_text("#!/bin/sh\ncat <<'EOF'\n" + output + "EOF\n")
                script.chmod(0o755)
            process = subprocess.Popen(
                ["i3blocks", "-c", str(config_path)],
                env={**os.environ, "HOME": directory}, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                output, errors = process.communicate(timeout=1)
            except subprocess.TimeoutExpired:
                process.terminate()
                output, errors = process.communicate(timeout=3)
            self.assertEqual(errors, "")
            updates = [json.loads(line.lstrip(",")) for line in output.splitlines()
                       if line.lstrip(",").startswith("[{")]
            return [block for block in updates[-1] if block.get("name")]

    def test_redshift_precedes_volume_and_song_can_disappear(self):
        config = (ROOT / "dot_config/i3blocks/i3blocks-4k.conf.tmpl").read_text()
        blocks = self.status_blocks(config)
        self.assertEqual([block["name"] for block in blocks],
                         ["redshift", "volume", "spotify", "calendar"])
        redshift, volume, song, _ = blocks
        self.assertEqual(redshift["full_text"], "🌡️ 4500 K")
        self.assertEqual(volume["full_text"], "🔉75%")
        self.assertEqual(volume["short_text"], "🔉75")
        self.assertIn("Artist - Long song", song["full_text"])
        self.assertEqual(song["short_text"], "<span></span>")
        self.assertEqual(song["color"], "#abcdef")

    def test_left_desktop_bar_has_full_and_short_labels_after_redshift(self):
        template = (ROOT / "dot_config/i3blocks/i3blocks-secondary.conf.tmpl").read_text()
        config = subprocess.check_output(
            ["chezmoi", "execute-template"], text=True,
            input='{{ with dict "chezmoi" (dict "hostname" "desktop") }}' + template + "{{ end }}",
        )
        blocks = self.status_blocks(config)
        self.assertEqual([block["name"] for block in blocks], ["redshift", "dnd", "volume", "calendar"])
        self.assertEqual([block["full_text"] for block in blocks],
                         ["🌡️ 4500 K", "🔔Notis", "🔉75%", "📅Sat 11/28 12:34"])
        self.assertEqual([block["short_text"] for block in blocks], ["🌡️ 4500 K", "🔔", "🔉75", "12:34"])
        self.assertEqual([block["color"] for block in blocks[-2:]], ["#ffffff", "#ffffff"])


if __name__ == "__main__":
    unittest.main()
