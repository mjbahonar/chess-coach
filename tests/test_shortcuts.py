"""The shortcuts with an icon. They are made in a folder for the test, never in the real Start menu."""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coach import shortcuts
from test_system import Temp


class Shortcuts(Temp):
    def setUp(self):
        super().setUp()
        for where in ("start", "desktop"):
            (self.home / where).mkdir()
        self.app = self.home / "برنامه & chess"  # a folder with a Persian name must work too
        self.app.mkdir()
        for name, value in {"folder": lambda where: self.home / where, "APP": self.app}.items():
            p = mock.patch.object(shortcuts, name, value)
            p.start()
            self.addCleanup(p.stop)

    @unittest.skipUnless(sys.platform == "win32", "Windows only")
    def test_add_refresh_and_remove(self):
        self.assertEqual(shortcuts.found(), {"start": False, "desktop": False})
        shortcuts.switch("start", True)
        self.assertEqual(shortcuts.found(), {"start": True, "desktop": False})
        link = self.home / "start" / shortcuts.NAME
        self.assertIn(str(self.app).encode("utf-16-le"), link.read_bytes())
        self.assertIn("logo.ico".encode("utf-16-le"), link.read_bytes())
        shortcuts.refresh()  # only what is there already, and the one in the app's own folder
        self.assertTrue((self.app / shortcuts.NAME).exists())
        self.assertFalse(shortcuts.found()["desktop"])
        shortcuts.switch("start", False)
        shortcuts.switch("start", False)
        self.assertEqual(shortcuts.found(), {"start": False, "desktop": False})
        self.assertRaises(ValueError, shortcuts.switch, "elsewhere", True)

    @unittest.skipUnless(sys.platform == "win32", "Windows only")
    def test_it_starts_the_app(self):
        (self.app / "start.bat").write_text('@echo off\ncd /d "%~dp0"\necho ok> started.txt\n')
        shortcuts.switch("desktop", True)
        os.startfile(self.home / "desktop" / shortcuts.NAME)  # what a double click does
        for _ in range(100):
            if (self.app / "started.txt").exists():
                break
            time.sleep(0.1)
        self.assertTrue((self.app / "started.txt").exists())

    def test_other_systems(self):
        with mock.patch.object(sys, "platform", "linux"):
            self.assertEqual(shortcuts.found(), {})
            shortcuts.refresh()
            self.assertRaises(ValueError, shortcuts.switch, "start", True)


if __name__ == "__main__":
    unittest.main()
