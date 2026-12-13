import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/executable_recover-usb-8tb'
UUID = 'b7213675-66d3-43d7-836a-db39ea53ab89'
TARGET = '/mnt/usb-8tb'


class UsbRecoveryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name)
        self.log = path / 'sudo.log'
        self.env = os.environ | {
            'PATH': f'{path}:{os.environ["PATH"]}',
            'UUID': UUID,
            'SUDO_LOG': str(self.log),
            'BLOCKS': f'/dev/sdz1 65:65 ext4 {UUID}',
            'MOUNTS': f'{TARGET} /dev/sdy1 ext4 65:49 rw',
        }
        for command, script in {
            'findmnt': 'if [[ $* == *--fstab* ]]; then echo "UUID=$UUID ext4"; '
                       'elif [[ ! -e $SUDO_LOG ]]; then echo "$MOUNTS"; fi',
            'lsblk': 'if [[ $* == *--list* && $* == *--raw* ]]; then exit 1; fi; echo "$BLOCKS"',
            'sudo': 'echo "$*" >> "$SUDO_LOG"; '
                    'if [[ $1 == systemctl && ${BUSY:-0} == 1 ]]; then exit 1; fi',
        }.items():
            executable = path / command
            executable.write_text(f'#!/bin/bash\n{script}\n')
            executable.chmod(0o755)

    def run_script(self, mode):
        return subprocess.run(['bash', SCRIPT, mode, '--plain'], env=self.env,
                              capture_output=True, text=True, timeout=5)

    def test_check_reports_renumbered_drive_without_sudo(self):
        result = self.run_script('--check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Stale mount: /dev/sdy1', result.stdout)
        self.assertIn('Reattached partition: /dev/sdz1', result.stdout)
        self.assertFalse(self.log.exists())

    def test_apply_stops_stale_mount_and_mounts_uuid_read_only(self):
        result = self.run_script('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), [
            r'systemctl stop mnt-usb\x2d8tb.mount mnt-usb\x2d8tb.automount',
            f'mount -t ext4 -o ro,noload /dev/disk/by-uuid/{UUID} {TARGET}',
        ])

    def test_live_device_is_preserved(self):
        self.env['BLOCKS'] += '\n/dev/sdy1 65:49 ext4 unrelated'
        result = self.run_script('--apply')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('still present', result.stderr)
        self.assertFalse(self.log.exists())

    def test_busy_mount_aborts_before_mounting(self):
        self.env['BUSY'] = '1'
        result = self.run_script('--apply')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('Close shells and apps', result.stderr)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_reattached_device_mounted_elsewhere_is_preserved(self):
        self.env['MOUNTS'] += '\n/media/usb-recovery /dev/sdz1 ext4 65:65 ro'
        result = self.run_script('--apply')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('already mounted', result.stderr)
        self.assertFalse(self.log.exists())
