"""Run on macOS with python3 tests/test_bar_theme.py. Only writes to temporary homes."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BarThemeTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.install = ROOT / 'Install.command'
        self.use_home(Path(temp.name) / 'machine')

    def use_home(self, home):
        self.home = home
        self.shell = self.home / '.config/omniwm/shell'
        self.font = self.shell / 'wayline/fonts/MoonArcade-Regular.ttf'
        self.apple = self.shell / 'wayline/widgets/apple-menu/init.luau'

    def call(self, *options, status=0):
        result = subprocess.run(
            ['/bin/bash', self.install, '--sandbox', self.home, *options],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)

    def files(self):
        return {p.relative_to(self.home): p.read_bytes()
                for p in (self.home / '.config').rglob('*') if p.is_file()}

    def check_bar(self, pixel, hi):
        self.assertEqual(self.font.exists(), pixel)
        self.assertEqual(self.apple.exists(), pixel)
        for p in self.shell.rglob('*.luau'):
            self.assertNotIn('@pixel', p.read_text())
            self.assertNotIn('@OPTIONAL_CHAT_', p.read_text())
        chat = (self.shell / 'widgets/chat-badges/init.luau').read_text()
        self.assertIn('com.tencent.xinWeChat', chat)
        self.assertEqual('com.electron.redcity' in chat, hi)
        self.assertEqual('#756D83' in chat, pixel and hi)
        self.assertEqual('com.electron.redcity' in (self.shell.parent / 'settings.luau').read_text(), hi)
        for rel in ('wayline/lib/look.luau', 'wayline/widgets/workspaces/init.luau',
                    'wayline/widgets/omniwm/init.luau', 'widgets/chat-badges/init.luau'):
            self.assertEqual('Moon Arcade' in (self.shell / rel).read_text(), pixel)

    def test_switch_and_restore(self):
        for hi in (False, True):
            with self.subTest(hi=hi):
                self.call('--apply', *(['--with-hi'] if hi else []))
                self.check_bar(False, hi)
                original = self.files()
                self.call('--plan', '--bar-only', '--bar-theme', 'pixel')
                self.assertEqual(original, self.files())
                self.call('--apply', '--bar-only', '--bar-theme', 'pixel')
                self.check_bar(True, hi)
                pixel = self.files()
                changed = {k for k in original.keys() | pixel.keys() if original.get(k) != pixel.get(k)}
                self.assertEqual(len(changed), 7)
                self.assertTrue(all(str(k).startswith('.config/omniwm/shell/') for k in changed))
                self.call('--verify')
                self.call('--apply')
                self.assertEqual(pixel, self.files())
                self.call('--apply', '--bar-only', '--bar-theme', 'classic')
                self.assertEqual(original, self.files())
                self.call('--restore')
                self.assertEqual(pixel, self.files())
                self.call('--restore')
                self.assertEqual(original, self.files())

    def test_registered_skill_and_hi(self):
        self.call('--register-only')
        self.install = self.home / '.codex/skills/mac-moon/Install.command'
        self.use_home(self.home.parent / 'other-machine')
        self.call('--apply', '--bar-theme', 'pixel')
        self.check_bar(True, False)
        self.call('--apply', '--with-hi')
        self.check_bar(True, True)
        self.call('--apply', '--no-hi')
        self.check_bar(True, False)
        self.call('--verify', '--bar-theme', 'pixel')

    def test_protect_custom_files(self):
        self.call('--apply', '--bar-only', '--bar-theme', 'pixel', status=2)
        self.call('--apply', '--terminal-only', '--bar-theme', 'pixel', status=2)
        self.call('--apply', '--bar-theme', 'pixel')
        self.apple.write_text('-- custom widget')
        before = self.files()
        self.call('--apply', '--bar-only', '--bar-theme', 'classic', status=2)
        self.assertEqual(before, self.files())


if __name__ == '__main__':
    unittest.main()
