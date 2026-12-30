"""Run: .venv\\Scripts\\python -m unittest discover tests"""
import contextlib
import io
import re
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess

from coach import engine as eng
from coach import lichess
from coach.motifs import enrich, motifs
from coach.features import compare
from coach.lessons import LESSONS
from coach.explain import explain, net_material, tactic
from coach.store import Store


def line(board, sans):
    b, out = board.copy(), []
    for san in sans.split():
        out.append(b.push_san(san))
    return out


class Explain(unittest.TestCase):
    def check(self, fen, move, best, reply, **kw):
        b = chess.Board(fen)
        mv = b.parse_san(move)
        after = b.copy()
        after.push(mv)
        args = dict(mate_before=None, mate_after=None, win_before=50, win_after=10) | kw
        return explain(b, mv, line(b, best), line(after, reply), **args)

    def test_answer_that_threatens(self):
        w = self.check("r4rk1/pppbppbp/2n1q1p1/8/8/2NPPNP1/PPP1Q1BP/2KR3R w - - 3 12", "Rhe1", "Ng5 Qg4 Qxg4 Bxg4 Rde1 Bd7 h4 b6",
                       "Nb4 Nd4 Qa6 a4 Bxa4 Bxb7 Qxb7 Nxa4", win_before=49, win_after=26)
        self.assertEqual(w["text"], "The answer is Nb4. Black now wants to take the pawn on a2, close to White's king. It is attacked twice and defended once.")
        self.assertEqual(w["theme"], "King safety")
        self.assertIn("the queens come off the board", w["points"][0])

    def test_castling_names_the_move(self):
        w = self.check("r1bqkb1r/pppp1ppp/2n5/4p3/2B1P1n1/2N2N2/PPPP1PPP/R1BQ1RK1 b kq - 7 5", "h5", "Be7 Nd5 d6 Re1 O-O h3", "h3 d6 a4 Nd4 d3 Nxf3+",
                       win_before=58, win_after=50)
        self.assertEqual(w["text"], "In the better line Black castles on move 7, while here the king is still in the middle.")

    def test_a_piece_that_is_taken_back_is_no_threat(self):
        from coach.reasons import threat
        b = chess.Board("4k3/3p4/2p5/1P6/8/8/8/4K3 w - - 0 1")
        self.assertIsNone(threat(b, b.parse_san("bxc6")))

    def test_moved_into_capture(self):
        w = self.check("4k3/8/3p4/8/8/5N2/4P3/4K3 w - - 0 1", "Ne5", "Kd2 Kd7 Kd3", "dxe5 Kd2 Kd7")
        self.assertEqual(w["theme"], "Hanging piece")
        self.assertIn("already controls", w["points"][0])

    def test_left_defender(self):
        w = self.check("1r4k1/8/8/8/8/1B6/3N4/7K w - - 0 1", "Nf3", "Kg1 Kf8 Kf2", "Rxb3 Kg1 Kf8")
        self.assertEqual(w["theme"], "Hanging piece")
        self.assertIn("was defending the bishop on b3", w["points"][0])

    def test_fork(self):
        b = chess.Board("r3k3/8/8/1N6/8/8/8/4K3 w q - 0 1")
        theme, text = tactic(b, line(b, "Nc7+ Kd7 Nxa8 Kd6"), 5)
        self.assertEqual(theme, "Fork")
        self.assertIn("king on e8 and the rook on a8", text)

    def test_check_is_not_a_trap(self):
        b = chess.Board("1r2R3/2p2pk1/p2b2p1/3P2Bp/P6q/8/1P3PP1/R5K1 b - - 2 28")
        _, text = tactic(b, line(b, "Qh2+ Kf1 Qh1+ Ke2 Rxe8+ Be3 Qxa1"), 10)
        self.assertNotIn("traps", text)

    def test_capture_without_good_recapture(self):
        b = chess.Board("rn2kb1r/1ppqnpp1/p3b2p/3pP1B1/4P3/2N2N2/PPP1QPPP/2KR1B1R b kq - 1 8")
        _, text = tactic(b, line(b, "hxg5 exd5 Nxd5 Nxd5 Bxd5 e6 fxe6 Ne5"), 4)
        self.assertIn("bishop on g5, and White has no good way", text)

    def test_skewer(self):
        b = chess.Board("4q3/8/8/4k3/8/8/8/K6R w - - 0 1")
        theme, _ = tactic(b, line(b, "Re1+ Kd6 Rxe8 Kd7"), 9)
        self.assertEqual(theme, "Skewer")

    def test_missed_mate_and_allowed_mate(self):
        fen = "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"
        w = self.check(fen, "Rb1", "Ra8#", "h6 h3", mate_before=1)
        self.assertEqual(w["theme"], "Missed mate")
        w = self.check("r5k1/5ppp/8/8/8/8/5PPP/1R4K1 w - - 0 1", "Rb7", "h3 h6", "Ra1#", mate_after=-1)
        self.assertEqual(w["theme"], "Allowed mate")

    def test_positional_is_honest(self):
        w = self.check(chess.STARTING_FEN, "f3", "e4 e5 Nf3", "e5 e4 Nf6 Nc3")
        self.assertNotIn("material", w["title"])
        self.assertTrue(w["habit"])

    def test_even_trade_is_not_a_loss(self):
        b = chess.Board("4k3/8/2n5/8/3N4/8/8/2R1K3 b - - 0 1")
        self.assertEqual(net_material(b, line(b, "Nxd4 Rc8+ Kd7 Rh8 Ke7"), chess.BLACK), 3)
        b = chess.Board("4k3/3p4/2n5/8/3N4/8/8/4K3 w - - 0 1")
        self.assertEqual(net_material(b, line(b, "Nxc6 dxc6 Kd2 Kd7"), chess.WHITE), 0)


class Motifs(unittest.TestCase):
    def tags(self, fen, san, **kw):
        b = chess.Board(fen)
        return {m["tag"]: m["text"] for m in motifs(b, b.parse_san(san), **kw)}

    def test_relative_pin(self):
        t = self.tags("rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 0 4", "Bg5")
        self.assertIn("knight on f6 is pinned", t["Pin"])
        self.assertIn("queen on d8", t["Pin"])

    def test_absolute_pin(self):
        t = self.tags("rnbqk1nr/pppp1ppp/4p3/8/1bPP4/8/PP2PPPP/RNBQKBNR w KQkq - 1 3", "Nc3")
        self.assertNotIn("Pin", t)
        t = self.tags("rnbqkbnr/ppp2ppp/4p3/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3", "Bb4")
        self.assertIn("pinned to its king", t["Pin"])

    def test_fork_and_unsafe_fork(self):
        self.assertIn("Fork", self.tags("r3k3/8/8/1N6/8/8/8/4K3 w q - 0 1", "Nc7+"))
        self.assertNotIn("Fork", self.tags("r3k3/3b4/3b4/1N6/8/8/8/4K3 w q - 0 1", "Nc7+"))

    def test_material(self):
        fen = "4k3/3p4/2n5/8/3N4/8/8/4K3 w - - 0 1"
        self.assertIn("Trade", self.tags(fen, "Nxc6", cls="good"))
        self.assertIn("Left hanging", self.tags("4k3/8/3p4/8/8/5N2/4P3/4K3 w - - 0 1", "Ne5", cls="blunder"))
        self.assertIn("Sacrifice", self.tags("4k3/8/3p4/8/8/5N2/4P3/4K3 w - - 0 1", "Ne5", cls="best"))

    def test_defence_and_quiet(self):
        fen = "1r4k1/8/8/8/8/1B6/8/2N4K w - - 0 1"
        self.assertNotIn("Defence", self.tags(fen, "Kg1"))
        self.assertIn("Escape", self.tags("1r4k1/8/8/8/8/1B6/8/7K w - - 0 1", "Ba4", cls="best"))
        self.assertIn("bishop on b3", self.tags("1r4k1/8/8/8/8/1B6/8/R6K w - - 0 1", "Ra3", cls="best")["Defence"])
        self.assertIn("Quiet move", self.tags("4k3/8/8/8/8/8/8/4K3 w - - 0 1", "Kd1"))
        self.assertIn("Answers check", self.tags("4k3/8/8/8/8/8/4r3/4K3 w - - 0 1", "Kxe2"))

    def test_simple(self):
        self.assertIn("Castling", self.tags("4k3/8/8/8/8/8/8/4K2R w K - 0 1", "O-O"))
        self.assertIn("Checkmate", self.tags("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "Ra8#"))
        self.assertIn("Discovered check", self.tags("4k3/8/8/8/4N3/8/8/4RK2 w - - 0 1", "Nc3+"))


class Texts(unittest.TestCase):
    def test_every_theme_has_a_lesson(self):
        src = (Path(__file__).parent.parent / "coach" / "explain.py").read_text("utf8")
        src += (Path(__file__).parent.parent / "coach" / "features.py").read_text("utf8")
        for theme in re.findall(r'return "([A-Z][^"]+)", \(?f"|theme = "([^"]+)"|add\([^"]*"([^"]+)"', src):
            theme = "".join(theme)
            if theme[0].isupper() and theme != "Missed tactic":
                self.assertIn(theme, LESSONS)

    def test_castling_difference(self):
        b = chess.Board("r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 6 5")
        found = compare(b, line(b, "a3 O-O h3 d6"), line(b, "O-O O-O d3 d6"))
        self.assertEqual(found[0][0], "King safety")


class Stop(unittest.TestCase):
    def test_stop_and_resume(self):
        import app
        with tempfile.TemporaryDirectory() as tmp:
            s = Store(Path(tmp) / "t.db")
            game = eng.read_games("1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 *")[0]
            gid, _ = s.add_game(game, "both", "deep")
            other, _ = s.add_game(eng.read_games("1. d4 d5 *")[0], "both", "quick")
            w = app.Worker(s)
            t = threading.Thread(target=w.analyse, args=(gid,))
            t.start()
            while not w.progress:
                time.sleep(0.02)
            w.stop()
            t.join(10)
            self.assertFalse(t.is_alive())
            self.assertEqual([s.game(i)["status"] for i in (gid, other)], ["stopped", "stopped"])
            s.run("UPDATE games SET status='waiting' WHERE id=?", (other,))
            w.analyse(other)
            self.assertEqual(s.game(other)["status"], "done")
            s.db.close()


class Guests(unittest.TestCase):
    def test_games_of_other_people_are_not_your_mistakes(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = Store(Path(tmp) / "t.db")
            game = lambda w, b, moves="1. f3 e5 2. g4 Qh4#": eng.read_games(f'[White "{w}"]\n[Black "{b}"]\n\n{moves} *')[0]
            row = lambda i: (s.game(i)["side"], s.game(i)["guest"])
            first, _ = s.add_game(game("A", "B"), "auto", "quick")
            self.assertEqual(row(first), ("both", 0))  # nobody has said who the player is
            s.set_setting("lichess", "Me")
            mine, _ = s.add_game(game("me", "B"), "auto", "quick")
            other, _ = s.add_game(game("C", "D"), "auto", "quick")
            self.assertEqual([row(mine), row(other)], [("white", 0), ("both", 1)])
            for i in (first, mine, other):
                s.run("INSERT INTO mistakes(game_id,ply,color,san) VALUES(?,3,'white','g4'),(?,4,'black','Qh4#')", (i, i))
            self.assertEqual({m["game_id"] for m in s.mistakes()}, {first, mine})
            self.assertEqual(s.counts()["mistakes"], 3)
            s.run("UPDATE games SET side='black' WHERE id=?", (other,))  # "You played: Black" in Review
            self.assertEqual([m["ply"] for m in s.mistakes() if m["game_id"] == other], [4])
            s.close()


class Locked(unittest.TestCase):
    def test_queue_survives_a_locked_database(self):
        import app
        with tempfile.TemporaryDirectory() as tmp:
            s = Store(Path(tmp) / "t.db")
            gid, _ = s.add_game(eng.read_games("1. d4 d5 *")[0], "both", "quick")
            real, failed = s.all, []

            def flaky(sql, args=()):
                if "waiting" in sql and len(failed) < 2:
                    failed.append(1)
                    raise sqlite3.OperationalError("database is locked")
                return real(sql, args)
            s.all = flaky
            w = app.Worker(s)
            with contextlib.redirect_stdout(io.StringIO()):
                w.start()
                for _ in range(200):
                    if s.game(gid)["status"] == "done":
                        break
                    time.sleep(0.1)
                self.assertEqual((s.game(gid)["status"], len(failed)), ("done", 2))
                self.assertTrue(w.close())
            s.db.close()


class Lichess(unittest.TestCase):
    def test_a_connection_that_breaks_off(self):
        import http.client
        import urllib.request
        from coach import chesscom, practice
        answer = mock.MagicMock()
        answer.__enter__.return_value.read.side_effect = http.client.IncompleteRead(b"12", 100)
        with mock.patch.object(urllib.request, "urlopen", return_value=answer):
            for fetch in (lambda: lichess.fetch("someone", 3), lambda: lichess.total("someone"), lambda: chesscom.fetch("someone", 3),
                          practice.daily, lambda: practice.from_lichess("mix", 1200, 3, set())):
                with self.assertRaisesRegex(ValueError, "Check your internet connection"):
                    fetch()

    def test_sources(self):
        for link in ("https://lichess.org/abcdEFGH", "lichess.org/abcdEFGH1234", "https://lichess.org/game/abcdEFGH", "https://lichess.org/abcdEFGH/black#12"):
            self.assertEqual(lichess.GAME.fullmatch(link)[1], "abcdEFGH")
        for user in ("Some_Player", "@Some_Player", "https://lichess.org/@/Some_Player", "https://lichess.org/@/Some_Player/all"):
            self.assertIsNone(lichess.GAME.fullmatch(user))
            self.assertEqual(lichess.USER.fullmatch(user)[1], "Some_Player")
        for bad in ("", "a b", "https://evil.com/abcdEFGH", "../../x"):
            with self.assertRaises(ValueError):
                lichess.fetch(bad, 5)


class Deleted(unittest.TestCase):
    """Another game must never get the number, and with it the analysis or history, of a deleted one."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "a.db"

    def add(self, store, name, moves):
        return store.add_game(eng.read_games(f'[White "{name}"]\n\n{moves} *')[0], "white", "quick")[0]

    def test_numbers_are_not_used_again(self):
        store = Store(self.path)
        old = self.add(store, "Old", "1. e4 e5")
        store.games()
        store.run("INSERT INTO answers(day, key, right) VALUES('2026-01-01', ?, 1)", (f"game:{old}:1",))
        store.run("DELETE FROM games WHERE id=?", (old,))
        new = self.add(store, "New", "1. d4 d5 2. c4")
        self.assertNotEqual(new, old)
        self.assertTrue(store.games()[0]["fen"].startswith("rnbqkbnr/ppp1pppp/8/3p4/2PP4"))
        store.run("DELETE FROM games WHERE id=?", (new,))
        store.close()
        store = Store(self.path)  # after a new start the history still knows the first one
        self.addCleanup(store.close)
        self.assertGreater(self.add(store, "Newer", "1. c4"), old)

    def test_deleted_while_it_is_analysed(self):
        import app
        store = Store(self.path)
        self.addCleanup(store.close)
        store.set_setting("explain_version", app.VERSION)
        begun, go_on = threading.Event(), threading.Event()
        found = {"probed": 1, "summary": {}, "plies": [], "start": {"fen": "old"}}

        def analyse(engine, game, level, step):
            if game.headers["White"] == "Old":
                begun.set()
                go_on.wait(10)
            return found | {"start": {"fen": game.headers["White"]}}
        with mock.patch.object(eng, "analyse_game", analyse), mock.patch.object(eng, "open_engine", contextlib.nullcontext):
            old, worker = self.add(store, "Old", "1. e4 e5"), app.Worker(store)
            worker.start()
            self.assertTrue(begun.wait(10))
            worker.stop(old)
            store.run("DELETE FROM games WHERE id=?", (old,))
            new = self.add(store, "New", "1. d4 d5")
            worker.wake.set()
            go_on.set()
            until = time.time() + 10
            while store.game(new)["status"] != "done" and time.time() < until:
                time.sleep(0.02)
            worker.close()
        self.assertEqual(store.game(new)["analysis"]["start"]["fen"], "New")


class Parsing(unittest.TestCase):
    def test_unusable_games_do_not_stop_the_others(self):
        good = '[White "Good"]\n\n1. e4 e5 *\n\n'
        for name, bad in {"chess960": '[SetUp "1"]\n[Variant "Chess960"]\n[FEN "bqnrkbrn/pppppppp/8/8/8/8/PPPPPPPP/BQNRKBRN w KQkq - 0 1"]\n\n1. e4 *',
                          "position": '[SetUp "1"]\n[FEN "8/8/8/8/8/8/8/K7 w - - 0 1"]\n\n1. Ka2 *', "passed turn": "1. e4 -- 2. d4 *"}.items():
            with self.subTest(name):
                self.assertEqual([g.headers["White"] for g in eng.read_games(f"{good}{bad}\n\n{good}", skip_bad=True)], ["Good", "Good"])
                with self.assertRaises(ValueError):
                    eng.read_games(bad)

    def test_errors(self):
        for bad in ("", "hello", "1. e4 e5 2. Ke4", '[Variant "Atomic"]\n\n1. e4 e5'):
            with self.assertRaises(ValueError, msg=bad):
                eng.read_games(bad)

    def test_many(self):
        self.assertEqual(len(eng.read_games('[White "A"]\n\n1. e4 *\n\n[White "B"]\n\n1. d4 *')), 2)


class EndToEnd(unittest.TestCase):
    def test_scholars_mate(self):
        pgn = '[White "Ann"]\n[Black "Bob"]\n\n1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0'
        game = eng.read_games(pgn)[0]
        with eng.open_engine() as engine:
            a = eng.analyse_game(engine, game, "quick")
        nf6 = a["plies"][5]
        self.assertEqual((nf6["san"], nf6["cls"], nf6["why"]["theme"]), ("Nf6", "blunder", "Allowed mate"))
        self.assertNotIn("why", a["plies"][6])
        text = eng.annotated_pgn(str(game), a)
        self.assertEqual(len(list(eng.read_games(text)[0].mainline_moves())), 7)
        self.assertIn("allows a forced mate", text.replace("\n", " "))

        with tempfile.TemporaryDirectory() as tmp:
            s = Store(Path(tmp) / "t.db")
            gid, new = s.add_game(game, "black", "quick")
            self.assertTrue(new)
            self.assertEqual(s.add_game(game, "black", "quick"), (gid, False))
            s.run("UPDATE games SET side='both'")
            s.add_game(game, "black", "quick")
            self.assertEqual(s.game(gid)["side"], "black")
            s.save_analysis(gid, a)
            self.assertTrue(all(m["color"] == "black" for m in s.mistakes()))
            self.assertTrue(s.mistakes())
            self.assertEqual(s.mistakes()[-1]["uci"], "g8f6")
            s.run("UPDATE mistakes SET note='look', learned=1 WHERE san='Nf6'")
            s.save_analysis(gid, a)
            self.assertEqual([(m["note"], m["learned"]) for m in s.mistakes() if m["san"] == "Nf6"], [("look", 1)])
            s.set_setting("theme", "dark")
            s.set_setting("theme", "light")
            self.assertEqual(s.settings(), {"theme": "light"})
            shown = enrich(s.game(gid))["analysis"]["plies"]
            self.assertEqual(shown[-1]["motifs"][0]["tag"], "Checkmate")
            self.assertEqual(s.guess_side("Bob", "Cid"), "white")
            s.run("DELETE FROM games WHERE id=?", (gid,))
            self.assertEqual(s.all("SELECT * FROM mistakes"), [])
            s.db.close()


if __name__ == "__main__":
    unittest.main()
