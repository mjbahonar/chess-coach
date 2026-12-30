"""Ports, choosing a database, and downloads (from a small local server, never the internet)."""
import hashlib
import io
import json
import os
import socket
import sys
import tempfile
import threading
import time
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app
from coach import downloads as dl
from coach import engine as eng
from coach import paths
from coach.motifs import enrich
from coach.store import Store, check


class Temp(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        for name, value in {"HOME": home, "DATA": home / "data", "DOWNLOADS": home / "downloads", "CONFIG": home / "data" / "config.json", "ENGINE": home / "downloads" / "stockfish",
                            "PUZZLES": home / "downloads" / "puzzles" / "p.csv.zst",
                            "OPENINGS": home / "downloads" / "openings", "TABLES": home / "downloads" / "endgames"}.items():
            p = mock.patch.object(paths, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.home = home


class Ports(Temp):
    def test_busy_port_moves_on(self):
        for host in ("127.0.0.1", "0.0.0.0"):
            with self.subTest(host), socket.socket() as other:
                other.bind((host, 0))
                other.listen()
                busy = other.getsockname()[1]
                server, running = app.open_server(busy)
                self.addCleanup(server.server_close)
                self.assertIsNone(running)
                self.assertNotEqual(server.server_address[1], busy)

    def test_all_ten_busy(self):
        real = app.Server

        def only_any(address, handler):
            if address[1]:
                raise PermissionError("reserved")
            return real(address, handler)
        with mock.patch.object(app, "Server", only_any), mock.patch.object(app, "running_build", lambda p: None):
            server, _ = app.open_server(8765)
        self.addCleanup(server.server_close)
        self.assertGreater(server.server_address[1], 0)


class Tidy(Temp):
    def test_old_folders_move(self):
        for name, text in {"data/puzzles/p.csv.zst": "P", "data/puzzles/x.part": "half", "engine/stockfish.exe": "S",
                           "data/chess.db": "D"}.items():
            f = self.home / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        paths.tidy()
        left = sorted(p.relative_to(self.home).as_posix() for p in self.home.rglob("*") if p.is_file())
        self.assertEqual(left, ["data/chess.db", "downloads/puzzles/p.csv.zst", "downloads/stockfish/stockfish.exe"])
        self.assertFalse((self.home / "engine").exists())


class Requests(Temp):
    def test_every_coach_is_served(self):
        import http.client
        H = app.Handler
        with mock.patch.object(eng, "find_engine", lambda: None):
            H.open_database(self.home / "a.db")
            server = app.Server(("127.0.0.1", 0), H)
            threading.Thread(target=server.serve_forever, daemon=True).start()

            def get(path):
                c = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
                c.request("GET", path)
                r = c.getresponse()
                body = r.read().decode("utf8")
                c.close()
                return r.status, body
            try:
                self.assertIn('data-tone="easy"', get("/")[1])
                for saved, used in {"exact": "exact", "easy": "easy", "teen": "teen", '"><script>': "easy"}.items():
                    H.store.set_setting("tone", saved)
                    self.assertIn(f'data-tone="{used}">', get("/")[1])
                    self.assertEqual(get(f"/coaches/{used}.svg")[0], 200)
                self.assertEqual(get("/coaches/nobody.svg")[0], 404)
                for name in ("staunty", "classic", "modern"):
                    for piece in (c + p for c in "wb" for p in "KQRBNP"):
                        status, svg = get(f"/pieces/{name}/{piece}.svg")
                        self.assertTrue(status == 200 and "viewBox" in svg.split(">")[0] and " width=" not in svg.split(">")[0], (name, piece))
                self.assertEqual(get("/pieces/other/wK.svg")[0], 404)
                H.store.set_setting("board", '"><script>')
                H.store.set_setting("colour", "blue")
                page = get("/")[1]
                self.assertTrue('data-mode="system"' in page and 'data-colour="blue"' in page and 'data-board="theme"' in page)
                self.assertNotIn("data-theme=", page.split(">")[1])  # the browser knows what the system uses
                H.store.set_setting("mode", "dark")
                self.assertIn('data-theme="dark"', get("/")[1])
            finally:
                server.shutdown()
                server.server_close()
                H.worker.close()
                H.store.close()
                H.store = H.worker = None

    def test_a_game_without_an_analysis_can_be_seen(self):
        store = Store(self.home / "plain.db")
        try:
            pgn = '[White "Ann"]\n[Black "Bob"]\n[Result "0-1"]\n\n1. f3 {[%clk 0:01:00]} e5 2. g4 Qh4# 0-1'
            store.run("INSERT INTO games(key, pgn, white, black, result, date, event, side, level, status) VALUES('k',?,?,?,?,'','','white','quick','stopped')", (pgn, "Ann", "Bob", "0-1"))
            row = store.games()[0]
            self.assertEqual((row["uci"], row["fen"].split()[0]), ("d8h4", "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR"))
            game = enrich(store.game(row["id"]))
            self.assertTrue(game["plain"])
            self.assertEqual([p["san"] for p in game["analysis"]["plies"]], ["f3", "e5", "g4", "Qh4#"])
            self.assertTrue(all(not p["cls"] and "why" not in p and p["legal"] is not None for p in game["analysis"]["plies"]))
            self.assertIsNone(store.all("SELECT analysis FROM games")[0]["analysis"])
        finally:
            store.close()

    def test_bad_input_gets_an_answer(self):
        import http.client
        H = app.Handler
        with mock.patch.object(eng, "find_engine", lambda: None):
            H.open_database(self.home / "a.db")
            server = app.Server(("127.0.0.1", 0), H)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for path, body in {"/api/import": b"x" * (app.MAX_BODY + 5), "/api/import?": b'{"pgn":"1. e4 *","level":["x"]}',
                                   "/api/reveal": b'{"what":["x"]}', "/api/practice/result": b'{"key":"game:99999999999999999999:1"}',
                                   "/api/database": b'{"create":"CON"}'}.items():
                    c = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
                    c.request("POST", path, body)
                    self.assertIn(c.getresponse().status, (200, 400, 413), path)
                    c.close()
            finally:
                server.shutdown()
                server.server_close()
                H.worker.close()
                H.store.close()
                H.store = H.worker = None


class Looks(unittest.TestCase):
    def test_old_choice(self):
        self.assertEqual(app.looks({"theme": "dark"})["mode"], "dark")
        self.assertEqual(app.looks({"theme": "light"}), {"mode": "system", "colour": "sage", "board": "theme", "pieces": "staunty"})
        self.assertEqual(app.looks({"theme": "dark", "mode": "system"})["mode"], "system")


class Databases(Temp):
    def tearDown(self):
        if app.Handler.worker:
            app.Handler.worker.close()
            app.Handler.store.close()
        app.Handler.store = app.Handler.worker = None

    def test_switch_keeps_games_and_look(self):
        a, b = self.home / "a.db", self.home / "b.db"
        H = app.Handler
        with mock.patch.object(eng, "find_engine", lambda: None):
            H.open_database(a)
            H.store.set_setting("theme", "dark")
            H.store.add_game(eng.read_games("1. e4 e5 *")[0], "white", "quick")
            H.open_database(b)
            self.assertEqual(H.store.counts()["games"], 0)
            self.assertEqual(H.store.settings()["theme"], "dark")
            H.open_database(a)
            self.assertEqual(H.store.counts()["games"], 1)

    def test_switch_while_analysing_resumes(self):
        a, b, H, started = self.home / "a.db", self.home / "b.db", app.Handler, threading.Event()

        def slow(engine, game, level, step):
            for i in range(1000):
                started.set()
                step(i, 1000)
                time.sleep(0.01)
        with mock.patch.object(eng, "open_engine", lambda: mock.MagicMock()), mock.patch.object(eng, "analyse_game", slow):
            H.open_database(a)
            H.store.add_game(eng.read_games("1. e4 e5 *")[0], "white", "quick")
            H.worker.wake.set()
            self.assertTrue(started.wait(5))
            H.open_database(b)
        s = Store(a)
        self.assertEqual(s.games()[0]["status"], "waiting")
        s.close()

    def test_queue_goes_on_when_a_switch_fails(self):
        H, found = app.Handler, {"probed": 1, "summary": {}, "plies": [], "start": {"fen": "x"}}
        with mock.patch.object(eng, "open_engine", lambda: mock.MagicMock()), mock.patch.object(eng, "analyse_game", lambda *a: found):
            H.open_database(self.home / "a.db")
            first = H.worker
            with mock.patch.object(app.Worker, "close", lambda w: (setattr(w, "closing", True), w.wake.set()) and False):
                self.assertRaises(ValueError, H.open_database, self.home / "b.db")
            self.assertEqual(H.store.path.name, "a.db")
            H.store.add_game(eng.read_games("1. e4 e5 *")[0], "white", "quick")
            H.worker.wake.set()
            until = time.time() + 10
            while H.store.games()[0]["status"] != "done" and time.time() < until:
                time.sleep(0.02)
            self.assertEqual(H.store.games()[0]["status"], "done")
            self.assertFalse(first.is_alive())

    def test_foreign_files_are_refused_untouched(self):
        import sqlite3
        other, text = self.home / "other.db", self.home / "text.db"
        db = sqlite3.connect(other)
        db.execute("CREATE TABLE games (x)")
        db.commit()
        db.close()
        text.write_text("hello")
        for f in (other, text):
            before = f.read_bytes()
            self.assertRaises(ValueError, check, f)
            self.assertEqual(f.read_bytes(), before)
        self.assertRaises(ValueError, check, self.home / "missing.db")

    def test_missing_choice_falls_back(self):
        paths.save_config(database=str(self.home / "gone.db"))
        self.assertEqual(app.start_database(None), self.home / "data" / "chess.db")


class Downloading(Temp):
    def setUp(self):
        super().setUp()
        files = self.files = {}

        class Files(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                if self.path not in files:
                    return self.send_error(404)
                data, claimed = files[self.path]
                self.send_response(200)
                self.send_header("Content-Length", str(claimed))
                self.end_headers()
                try:
                    self.wfile.write(data)
                except OSError:
                    pass
        self.web = ThreadingHTTPServer(("127.0.0.1", 0), Files)
        threading.Thread(target=self.web.serve_forever, daemon=True).start()
        self.addCleanup(self.web.server_close)
        self.addCleanup(self.web.shutdown)
        self.base = f"http://127.0.0.1:{self.web.server_address[1]}"

    def finish(self, kind):
        d = dl.Downloads()
        d.start(kind)
        for _ in range(500):
            if not d.state[kind]["running"]:
                return d.state[kind]
            time.sleep(0.01)
        self.fail("download did not end")

    def leftovers(self):
        return [p for p in self.home.rglob("*") if p.suffix in (".part", ".zip")]

    def test_puzzles(self):
        from compression import zstd
        text = ("PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl,OpeningTags\n"
                "00008,r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24,f2g3 e6e7 b2b1 b3c1 b1c1 h6c1,1787,1,1,1,"
                "crushing hangingPiece,x,\n")
        data = zstd.compress(text.encode())
        self.files["/p"] = data, len(data)
        with mock.patch.object(dl, "PUZZLE_URL", self.base + "/p"):
            self.assertEqual(self.finish("puzzles")["error"], "")
        p, = dl.sample_puzzles()
        self.assertEqual((p["id"], p["rating"], p["fen"].split()[1]), ("00008", 1787, "w"))

    def test_broken_download_leaves_nothing(self):
        self.files["/p"] = b"\x28\xb5\x2f\xfdhalf", 1000
        with mock.patch.object(dl, "PUZZLE_URL", self.base + "/p"):
            self.assertIn("connection was lost", self.finish("puzzles")["error"])
        self.assertFalse(paths.PUZZLES.exists())
        self.assertEqual(self.leftovers(), [])

    def test_server_error_and_no_connection(self):
        with mock.patch.object(dl, "PUZZLE_URL", self.base + "/nothing-here"):
            self.assertIn("answered with an error (404)", self.finish("puzzles")["error"])
        with mock.patch.object(dl, "PUZZLE_URL", "http://127.0.0.1:1/p"):
            self.assertEqual(self.finish("puzzles")["error"], "Download failed: the connection was lost. Try again.")

    def test_wrong_file_is_removed(self):
        self.files["/p"] = b"<html>busy</html>", 17
        with mock.patch.object(dl, "PUZZLE_URL", self.base + "/p"):
            self.assertIn("something other", self.finish("puzzles")["error"])
        self.assertFalse(paths.PUZZLES.exists())

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_engine(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("stockfish/README.md", "x")
            z.writestr("stockfish/stockfish-windows-x86-64-universal.exe", b"program")
        data = buf.getvalue()
        self.files["/z"] = data, len(data)
        for digest, ok in ((hashlib.sha256(data).hexdigest(), True), ("0" * 64, False)):
            release = {"assets": [{"name": f"stockfish-windows-{c}-universal.zip", "digest": "sha256:" + digest,
                                   "browser_download_url": self.base + "/z"} for c in ("x86-64", "arm64")]}
            body = json.dumps(release).encode()
            self.files["/api"] = body, len(body)
            (paths.ENGINE / "stockfish.exe").unlink(missing_ok=True)
            with mock.patch.object(dl, "STOCKFISH_API", self.base + "/api"), mock.patch.object(dl, "STOCKFISH_FILES", self.base):
                state = self.finish("engine")
            self.assertEqual((paths.ENGINE / "stockfish.exe").exists(), ok, state)
            self.assertEqual(self.leftovers(), [])


if __name__ == "__main__":
    unittest.main()
