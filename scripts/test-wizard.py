#!/usr/bin/env python3
"""Exercise distribution detection without modifying the host."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import wizard


class WizardTests(unittest.TestCase):
    def test_os_release(self):
        release = wizard.parse_os_release('ID=linuxmint\nID_LIKE="ubuntu debian"\nPRETTY_NAME="Linux Mint 22"\nBAD=x')
        self.assertEqual(release, {'ID': 'linuxmint', 'ID_LIKE': 'ubuntu debian',
                                   'PRETTY_NAME': 'Linux Mint 22'})

    def test_distribution_family(self):
        for distro, like, manager in (
            ('debian', '', 'apt'), ('linuxmint', 'ubuntu debian', 'apt'),
            ('nobara', 'fedora', 'dnf'), ('manjaro', 'arch', 'pacman'),
            ('opensuse-tumbleweed', 'suse', 'zypper'), ('alpine', '', 'apk'),
            ('void', '', 'xbps-install'),
        ):
            with self.subTest(distro=distro):
                result = wizard.package_manager({'ID': distro, 'ID_LIKE': like}, lambda name: name)
                self.assertEqual(result[0], manager)

    @patch('scripts.wizard.os.geteuid', return_value=1000)
    def test_package_command_deduplicates_fontconfig(self, _):
        result = wizard.package_command(['fc-match', 'fc-cache', 'zsh'], {'ID': 'debian'},
                                        lambda name: name if name in ('apt', 'sudo') else None)
        self.assertEqual(result, ['sudo', 'apt', 'install', 'fontconfig', 'zsh'])

    def test_unknown_distribution(self):
        self.assertIsNone(wizard.package_manager({'ID': 'nixos'}, lambda name: name))

    def test_color_preference(self):
        for mode, expected in (('always', True), ('never', False)):
            with self.subTest(mode=mode), patch('scripts.wizard.COLOR_MODE', mode):
                self.assertEqual('\033[' in wizard.color('test', 'accent'), expected)

    @patch('scripts.wizard.subprocess.run')
    def test_dry_run_never_executes(self, run):
        self.assertEqual(wizard.execute([['appearance', 'midnight', '--effects', 'off']], True), 0)
        run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
