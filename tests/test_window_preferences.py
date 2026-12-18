"""Check the rendered desktop defaults in an isolated home on macOS."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WindowPreferencesTest(unittest.TestCase):
    def test_fresh_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / 'machine'
            result = subprocess.run(
                ['/bin/bash', ROOT / 'Install.command', '--sandbox', home, '--apply'],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            kitty = home / '.config/kitty'
            self.assertIn('include mac-moon/theme.conf', (kitty / 'kitty.conf').read_text().splitlines())
            theme = (kitty / 'mac-moon/theme.conf').read_text()
            omni = (home / '.config/omniwm/settings.luau').read_text()

        options = dict(line.split(None, 1) for line in theme.splitlines()
                       if line.strip() and not line.lstrip().startswith('#'))
        self.assertEqual(options['hide_window_decorations'], 'titlebar-only')
        self.assertEqual(options['window_padding_width'], '8')
        self.assertEqual(float(options['background_opacity']), 1.0)
        self.assertEqual(options['background_blur'], '0')

        self.assertIn('provider = "kitty"', omni)
        self.assertRegex(omni, r'kitty\s*=\s*\{[^}]*\bopacity\s*=\s*1(?:\.0+)?\s*,')
        self.assertIn('defaultLayoutType = "niri"', omni)
        layouts = re.findall(r'layoutType = "(\w+)".*?\bname = "(\d+)"', omni, re.S)
        self.assertCountEqual(layouts, [('dwindle', '1')] + [('default', str(i)) for i in range(2, 10)])
        self.assertRegex(omni, r'dwindle\s*=\s*\{[^}]*singleWindowFit = "1280x1080"')
        self.assertRegex(omni, r'dwindle\s*=\s*\{[^}]*useGlobalGaps = true')
        self.assertIn('gaps = { size = 8, outer = { top = 10, left = 10, right = 10, bottom = 10 }', omni)


if __name__ == '__main__':
    unittest.main()
