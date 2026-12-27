"""The set-up window, files at an address of the user, and start.bat on a computer without anything."""
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import app
from coach import downloads as dl
from coach import endgames, library, paths
from coach import engine as eng
from coach.practice import frames, from_file
from test_system import Temp

ROW = "00008,r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24,f2g3 e6e7 b2b1 b3c1 b1c1 h6c1,1787,1,99,999,crushing hangingPiece,x,\n"
HEAD = "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl,OpeningTags\n"


def puzzle_file(path):
    """A small file built like the one of Lichess: independent blocks, each announced by its size."""
    blob = b""
    for text in (HEAD + ROW * 5, ROW * 5):
        block = dl.zstd.compress(text.encode())
        blob += (0x184D2A50).to_bytes(4, "little") + (4).to_bytes(4, "little") + len(block).to_bytes(4, "little") + block
    path.write_bytes(blob)
    return path


class Addresses(Temp):
    def setUp(self):
        super().setUp()
        self.mine = self.home / "فایل‌های من & more"  # Persian, spaces and an ampersand
        self.mine.mkdir()

    def refuse(self, kind, path, text):
        with self.assertRaisesRegex(ValueError, text):
            dl.use(kind, str(path))

    def test_puzzles(self):
        for wrong, text in (("Chess", "full address"), (self.mine / "no", "nothing at"), (self.mine, "not in that folder")):
            self.refuse("puzzles", wrong, text)
        bad = self.mine / "bad.csv.zst"
        for data in (b"", b"hello", dl.zstd.compress((HEAD + ROW).encode())):
            bad.write_bytes(data)
            self.refuse("puzzles", bad, "not the puzzle file")
        self.assertIsNone(paths.address("puzzles"))
        file = puzzle_file(self.mine / "lichess_db_puzzle.csv.zst")
        for text in (self.mine, f'"{file}"', f"  {file} "):
            dl.use("puzzles", str(text))
            self.assertEqual(paths.place("puzzles"), file)
        self.assertEqual(len(dl.sample_puzzles(3)), 3)
        self.assertTrue(from_file("hangingPiece", 1787, 1, set()))
        file.unlink()  # gone: the app's own file counts again, and the address is remembered
        self.assertEqual(paths.place("puzzles"), paths.PUZZLES)
        self.assertEqual(paths.address("puzzles"), file)
        dl.use("puzzles", "")
        self.assertIsNone(paths.address("puzzles"))

    def test_a_download_replaces_the_address_but_not_the_file(self):
        mine = puzzle_file(self.mine / "lichess_db_puzzle.csv.zst")
        dl.use("puzzles", str(mine))
        d = dl.Downloads()

        def fetch(url, target, state):
            target.parent.mkdir(parents=True)
            shutil.copy(mine, target)
        with mock.patch.object(d, "fetch", fetch):
            state = {"error": ""}
            d.work("puzzles", d.puzzles, state)
        self.assertEqual(state["error"], "")
        self.assertEqual(paths.place("puzzles"), paths.PUZZLES)
        self.assertTrue(mine.exists())
        self.assertIsNone(paths.address("puzzles"))

    def test_openings(self):
        (self.mine / "openings.db").write_bytes(b"not a database, really not one")
        self.refuse("openings", self.mine, "not an openings file")
        (self.mine / "openings.db").unlink()
        self.refuse("openings", self.mine, "not in that folder")
        db = sqlite3.connect(self.mine / "openings.db")
        db.executescript(library.SCHEMA)
        self.refuse("openings", self.mine, "not an openings file")  # empty
        db.execute("INSERT INTO names VALUES('A00','X','','e2e4','e4','p','f','e2e4',1,1)")
        db.commit()
        db.close()
        dl.use("openings", str(self.mine))
        self.assertEqual(library.path(), self.mine / "openings.db")
        self.assertEqual(len(library.ask("SELECT * FROM names")), 1)

    def test_endgames(self):
        self.addCleanup(endgames.close)
        self.refuse("endgames", self.mine, "no endgame tables")
        names = sorted(endgames.missing(self.mine))
        for n in names[1:]:
            (self.mine / n).write_bytes(b"x")
        self.refuse("endgames", self.mine, "not complete: 1 of")
        (self.mine / names[0]).write_bytes(b"x")
        self.assertFalse(endgames.ready())
        dl.use("endgames", str(self.mine / names[0]))
        self.assertTrue(endgames.ready())

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_engine(self):
        self.refuse("engine", self.mine, "not in that folder")
        (self.mine / "stockfish.txt").write_text("x")
        self.refuse("engine", self.mine / "stockfish.txt", "does not start")
        (self.mine / "stockfish.exe").write_text("x")
        self.refuse("engine", self.mine, "does not start")
        real = eng.find_engine()
        if real:
            shutil.copy(real, self.mine / "stockfish.exe")
            dl.use("engine", str(self.mine))
            self.assertEqual(eng.find_engine(), str(self.mine / "stockfish.exe"))

    def test_broken_config(self):
        for files in ([], "x", {"engine": 5, "puzzles": None}):
            paths.save_config(files=files)
            for kind in dl.SOURCES:
                self.assertEqual(paths.place(kind), paths.own(kind))
        paths.point("puzzles", self.mine)
        self.assertEqual(paths.place("puzzles"), self.mine)

    def test_first_start(self):
        self.assertTrue(app.Handler.first_start())
        paths.save_config(setup=True)
        self.assertFalse(app.Handler.first_start())


@unittest.skipUnless(os.name == "nt", "Windows only")
class StartFile(Temp):
    """start.bat with stand-ins for Python and winget; nothing is installed."""

    def setUp(self):
        super().setUp()
        self.app, self.bin = self.home / "my chess (1)", self.home / "bin"
        self.app.mkdir()
        self.bin.mkdir()
        shutil.copy(ROOT / "start.bat", self.app)
        shutil.copy(ROOT / "requirements.txt", self.app)
        (self.app / "app.py").write_text("import sys; print('APP', sys.argv[1:])")

    def start(self, *args, keys="N\n", **env):
        system = os.environ["SystemRoot"]
        clean = {k: v for k, v in os.environ.items() if not re.match("PY|VIRTUAL", k)}
        return subprocess.run([os.environ["COMSPEC"], "/c", str(self.app / "start.bat"), *args], input=keys, text=True, capture_output=True, timeout=80, cwd=self.home,
                              env=clean | {"PATH": f"{self.bin};{system}\\System32", "LocalAppData": str(self.home), "ProgramFiles": str(self.home)} | env)

    def test_windows_line_ends(self):  # without them cmd.exe can miss its labels
        text = (ROOT / "start.bat").read_bytes()
        self.assertEqual(text.count(b"\n"), text.count(b"\r\n"))

    def test_no_python(self):
        done = self.start()
        self.assertEqual(done.returncode, 1, done)
        self.assertIn("python.org/downloads", done.stdout)
        self.assertNotIn("APP", done.stdout)
        (self.bin / "winget.cmd").write_text("@echo WINGET %*\n")
        self.assertNotIn("WINGET", self.start(keys="N\n\n").stdout)  # not without a yes
        self.assertIn("WINGET install --id Python.Python.3.14", self.start(keys="Y\n\n").stdout)

    def test_makes_its_own_python(self):
        (self.bin / "python.cmd").write_text(f'@"{sys.base_prefix}\\python.exe" %*\n')
        (self.app / ".venv" / "Scripts").mkdir(parents=True)
        (self.app / ".venv" / "Scripts" / "python.exe").write_text("broken")
        done = self.start("--port", "1", PIP_NO_INDEX="1", PIP_FIND_LINKS=str(self.home))  # no packages to be had
        self.assertEqual(done.returncode, 1, done)
        self.assertIn("First start", done.stdout)
        self.assertIn("could not be downloaded", done.stdout)
        for package in ("chess", "backports"):
            (self.app / ".venv" / "Lib" / "site-packages" / package).mkdir()
            (self.app / ".venv" / "Lib" / "site-packages" / package / "__init__.py").touch()
        done = self.start("--port", "1")
        self.assertIn("APP ['--port', '1']", done.stdout, done)
        self.assertNotIn("Downloading", done.stdout)


if __name__ == "__main__":
    unittest.main()
