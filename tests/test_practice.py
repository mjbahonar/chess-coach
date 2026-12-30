"""Practice: choosing puzzles, judging answers and repeating what was missed."""
import json
import os
import struct
import sys
import tempfile
import time
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess

from coach import downloads, paths, practice
from coach import engine as eng
from coach.store import Store

PGN = '[White "Me"]\n[Black "You"]\n[WhiteElo "1100"]\n\n1. e4 e5 2. Qh5 Nc6 3. Qxe5+ *'
FEN = "r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24"
MOVES = "f2g3 e6e7 b2b1 b3c1 b1c1 h6c1"


def puzzle(i, rating=1100, themes="fork short"):
    return {"id": f"p{i}", "fen": chess.STARTING_FEN, "last": "e7e5", "moves": ["e2e4", "e7e5", "g1f3"],
            "rating": rating, "themes": themes.split()}


class Session(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        p = mock.patch.object(paths, "PUZZLES", Path(tmp.name) / "p.zst")
        p.start()
        self.addCleanup(p.stop)
        self.store = Store(Path(tmp.name) / "t.db")
        self.addCleanup(self.store.close)
        self.game, _ = self.store.add_game(eng.read_games(PGN)[0], "white", "quick")
        boards = [chess.Board()]
        for uci in ("e2e4", "e7e5", "d1h5", "b8c6", "h5e5"):
            boards.append(boards[-1].copy())
            boards[-1].push_uci(uci)
        plies = [{"ply": i + 1, "fen": boards[i + 1].fen(), "uci": boards[i + 1].peek().uci()} for i in range(5)]
        plies[4] |= {"number": 3, "color": "white", "san": "Qxe5+", "cls": "blunder", "best": {"san": "Bc4", "uci": "f1c4"}, "reply_line": [{"san": "Nxe5", "num": "3...", "uci": "c6e5"}],
                     "why": {"theme": "Hanging piece", "title": "t", "points": [], "chance": [50, 5], "text": "Bc4 was the move", "better": "b", "habit": "h", "idea": None}}
        self.store.save_analysis(self.game, {"start": {"fen": chess.STARTING_FEN}, "plies": plies, "summary": {}})
        self.p = practice.Practice(self.store)
        self.key = f"game:{self.game}:5"

    def later(self, days):
        class Later(date):
            @classmethod
            def today(cls):
                return date.today() + timedelta(days=days)
        return mock.patch.object(practice, "date", Later)

    def test_own_mistake_is_set_before_the_move(self):
        item, = self.p.session("own")
        self.assertEqual((item["key"], item["last"], item["steps"][0]["answer"]), (self.key, "b8c6", "f1c4"))
        self.assertEqual(item["why"]["text"], "")  # must not name the solution
        self.assertIn("h5e5", item["steps"][0]["legal"])
        self.assertEqual(self.p.level(), 1100)

    def test_missed_comes_back_tomorrow_then_spreads_out(self):
        self.p.result(self.key, False)
        self.assertEqual(self.p.overview()["due"], 0)
        with self.later(1):
            self.assertEqual([i["key"] for i in self.p.session("due")], [self.key])
            self.p.result(self.key, True)
            self.assertEqual(self.p.overview()["due"], 0)
        with self.later(4):
            self.assertEqual(self.p.overview()["due"], 1)

    def test_extra_practice_does_not_stretch_the_wait(self):
        first = self.p.result(self.key, True)["due"]
        self.assertEqual([self.p.result(self.key, True)["due"] for _ in range(3)], [first] * 3)

    def test_timed_run_keeps_score_and_brings_misses_back(self):
        with mock.patch.object(practice, "ladder", lambda level, count, theme: [puzzle(i) for i in range(4)]):
            self.assertEqual(len(self.p.rush()), 4)
            self.assertRaises(ValueError, self.p.rush, "9")
        done = self.p.rush_done("3", ["p0", "p1", "p1", "nonsense"], ["p2"])
        self.assertEqual((done["score"], done["best"], [m["id"] for m in done["missed"]]), (2, 2, ["p2"]))
        self.assertEqual(self.p.rush_done("3", ["p0"], [])["best"], 2)
        self.assertRaises(ValueError, self.p.rush_done, "9", [], [])
        self.assertEqual(self.p.session("due"), [])
        with self.later(1):
            self.assertEqual([i["key"] for i in self.p.session("due")], ["lichess:p2"])

    def test_two_tabs_at_once(self):
        for ids in ("a1", "b1"):
            with mock.patch.object(practice, "ladder", lambda level, count, theme: [puzzle(0) | {"id": ids}]):
                self.p.rush("3")
        self.assertEqual([m["id"] for m in self.p.rush_done("3", [], ["a1"])["missed"]], ["a1"])
        kept = {}
        practice.remember(kept, [{"id": str(i)} for i in range(1200)])
        self.assertEqual((len(kept), "0" in kept, "1199" in kept), (1000, False, True))

    def test_a_race_keeps_points_not_puzzles(self):
        with mock.patch.object(practice, "ladder", lambda level, count, theme: [puzzle(i) for i in range(4)]):
            self.p.rush("racer")
        done = self.p.rush_done("racer", ["p0"], [], 17)
        self.assertEqual((done["score"], done["solved"], done["best"]), (17, 1, 17))
        self.assertEqual(self.p.rush_done("racer", ["p0"], [], "x")["best"], 17)
        self.assertEqual(self.p.rush_done("storm", ["p0"], [], 99)["score"], 1)

    def test_progress(self):
        self.p.result(self.key, False)
        got = self.p.progress()
        self.assertEqual((got["streak"], got["days"][-1]["total"], got["days"][-1]["right"]), (1, 1, 0))
        self.assertEqual(got["themes"], [{"theme": "Hanging piece", "right": 0, "total": 1}])
        with self.later(1):  # today has not started yet, so the streak still stands
            self.assertEqual(self.p.progress()["streak"], 1)
        with self.later(3):
            self.assertEqual(self.p.progress()["streak"], 0)

    def test_deleting_the_game_removes_its_practice(self):
        self.p.result(self.key, False)
        self.store.run("DELETE FROM games WHERE id=?", (self.game,))
        self.assertEqual(self.p.rows(), {})
        self.assertRaises(ValueError, self.p.result, self.key, True)

    def test_lichess_puzzles_are_not_repeated_when_solved(self):
        with mock.patch.object(practice, "from_lichess", lambda a, l, n, seen: [puzzle(i) for i in range(10) if f"p{i}" not in seen]):
            first = self.p.session("theme", "Fork")
            self.assertEqual(len(first), 5)
            for i in first:
                self.p.result(i["key"], True)
            second = self.p.session("theme", "Fork")
        self.assertFalse({i["key"] for i in first} & {i["key"] for i in second})
        self.assertGreater(self.p.level(), 1100)
        with self.later(100):
            self.assertEqual(self.p.overview()["due"], 0)

    def test_a_game_deleted_a_moment_ago_is_skipped(self):
        mid = self.store.mistakes()[0]["id"]
        self.p.result(self.key, False)
        with mock.patch.object(self.store, "game", lambda _: None), self.later(2):
            self.assertEqual(self.p.session("own"), [])
            self.assertEqual(self.p.session("due"), [])
            self.assertRaisesRegex(ValueError, "no longer exists", self.p.session, "mistake", mistake=mid)

    def test_offline(self):
        with mock.patch.object(downloads, "ask", side_effect=OSError):
            self.assertRaisesRegex(ValueError, "Settings", self.p.session, "theme", "Fork")
            mid = self.store.mistakes()[0]["id"]
            self.assertEqual(len(self.p.session("mistake", mistake=mid)), 1)  # own position still works

    @unittest.skipUnless(downloads.zstd, "needs Python 3.14")
    def test_file(self):
        rows = [f"id{i},{FEN},{MOVES},{r},80,{pop},900,{t},x," for i, (r, pop, t) in enumerate(
            [(1100, 95, "hangingPiece long")] * 6 + [(2500, 95, "hangingPiece")] * 9 + [(1100, 10, "hangingPiece")] * 9
            + [(1100, 95, "pin")] * 9)]
        blob = b""
        for _ in range(3):
            z = downloads.zstd.compress(("cut\n" + "\n".join(rows) + "\ncut").encode())
            blob += struct.pack("<III", practice.SKIP_FRAME, 4, len(z)) + z
        paths.PUZZLES.write_bytes(blob)
        got = practice.from_file("hangingPiece", 1100, 5, {"id0"})
        self.assertEqual({p["rating"] for p in got}, {1100})
        self.assertTrue({p["id"] for p in got} <= {f"id{i}" for i in range(1, 6)})
        s = practice.steps(got[0]["fen"], got[0]["moves"])
        self.assertEqual([x["answer"] for x in s], ["e6e7", "b3c1", "h6c1"])
        self.assertEqual(s[0]["reply"], "b2b1")


class Judge(unittest.TestCase):
    def test_judge(self):
        if not eng.find_engine():
            self.skipTest("no Stockfish")
        start = chess.STARTING_FEN
        self.assertTrue(eng.judge(start, "d2d4", "e2e4")["right"])  # another good move counts
        self.assertFalse(eng.judge(start, "g2g4", "e2e4")["right"])
        self.assertRaises(ValueError, eng.judge, start, "e2e5", "e2e4")


if __name__ == "__main__":
    unittest.main()
