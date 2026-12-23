"""Reasons for quiet mistakes, the lesson each mistake points to, and the plan for today."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import chess

from coach import ideas, reasons, today
from coach.explain import explain
from coach.lessons import LESSONS
from coach.practice import Practice
from coach.store import Store
from test_system import Temp


def why(fen, played, best, mate=(None, None), win=(50, 35)):
    """Explain the first move of `played` against the first of `best`; both are lines of SAN moves."""
    lines = []
    for text in (played, best):
        board, line = chess.Board(fen), []
        for san in text.split():
            line.append(board.push_san(san))
        lines.append(line)
    return explain(chess.Board(fen), lines[0][0], lines[1], lines[0][1:], *mate, *win)


class Reasons(unittest.TestCase):
    def test_opening_habits(self):
        blocked = why("rnbqkbnr/pppp2pp/5p2/4p3/P3P3/5P2/1PPP2PP/RNBQKBNR b KQkq - 0 3", "Bd6 Nc3 Nc6 Bc4", "d5 d4 dxe4 fxe4")
        self.assertIn("blocks its own pawn", blocked["title"])
        self.assertEqual(blocked["study"], "opening/develop")
        early = why("rnbqkbnr/ppp2ppp/3p4/4p3/4P3/2N5/PPPP1PPP/R1BQKBNR w KQkq - 0 3", "Qh5 Nf6 Qd1 Be7", "d4 Nf6 Nf3 Nbd7")
        self.assertEqual(early["study"], "opening/queen")
        king = why(chess.STARTING_FEN, "f3 e5 Nc3 Nf6", "Nf3 d5 d4 Nf6")
        self.assertIn("diagonal to the king on e1", king["text"])
        self.assertEqual(len(king["points"]), len(set(king["points"])))

    def test_the_king_loses_his_shelter(self):
        fen = "r2q1rk1/pbpp1ppp/1p1b1P2/8/3BP2P/P2P4/1PP2P2/R2QKB1R b KQ - 0 15"
        w = why(fen, "gxf6 Qg4+ Kh8 Rg1 Rg8 Qxg8+ Qxg8", "Re8 Qg4 Bf8 fxg7 Bc5 Bc3", win=(30, 5))
        self.assertEqual((w["theme"], w["title"]), ("King safety", "gxf6 weakens the king"))
        self.assertIn("The answer is Qg4+.", w["text"])
        self.assertFalse(any("sheltering" in p for p in w["points"]))

    def test_opposition(self):
        w = why("8/8/4k3/8/8/4K3/4P3/8 w - - 0 1", "Kf4 Kf6 e3 Ke6", "Ke4 Kd6 Kf5 Ke7", win=(95, 50))
        self.assertIn("loses the opposition", w["title"])
        self.assertEqual(w["study"], "ending/opposition")

    def test_no_attack_talk_without_queens(self):
        w = why("7r/2R2p2/p3Pk2/5p2/PP5p/2P3r1/R5PK/8 b - - 0 33", "Kxe6 Re2+ Kf6 Rc6+ Kg7 Rf2", "fxe6 Rc4 Kg5 Re2 f4 Rxe6")
        self.assertNotIn(w["theme"], ("King safety", "Lost initiative", "Centre control"))

    def test_far_mates_are_not_the_point(self):
        w = why("4r3/8/p7/1p4PR/8/1P1k1K1P/P7/6r1 w - - 11 45", "Kf4 Rf1+ Kg3 Re3+", "Rh6 Rf8+ Rf6 Rxf6+", mate=(None, -22), win=(4, 2))
        self.assertNotEqual(w["theme"], "Allowed mate")
        self.assertIn("already losing", w["text"])

    def test_back_rank_lesson(self):
        w = why("6k1/5ppp/8/8/8/8/r4PPP/3R2K1 w - - 0 1", "h3 Kf8", "Rd8#", mate=(1, None), win=(99, 50))
        self.assertEqual((w["theme"], w["study"]), ("Missed mate", "middle/back"))

    def test_every_kind_has_texts_and_a_real_lesson(self):
        links = [x for v in reasons.LESSON.values() for x in ([v] if isinstance(v, str) else v)]
        for link in links + ["ending/opposition", "opening/queen", "middle/back"] + today.FIRST:
            self.assertIn(tuple(link.split("/")), ideas.BY_ID)
        self.assertEqual(set(LESSONS) - set(reasons.LESSON), set())
        self.assertIn("Missed tactic", reasons.LESSON)


class Today(Temp):
    def setUp(self):
        super().setUp()
        self.store = Store(self.home / "t.db")
        self.addCleanup(self.store.close)

    def test_new_player(self):
        t = today.overview(self.store)
        self.assertEqual([s["id"] for s in t["steps"]], ["lesson", "practice"])
        self.assertEqual((t["theme"], today.left(self.store)), ("", 2))
        with mock.patch.object(Practice, "puzzles", side_effect=ValueError("no internet")), self.assertRaises(ValueError):
            today.session(self.store, "practice")

    def test_first_games_change_the_plan(self):
        self.assertEqual(today.overview(self.store)["theme"], "")
        own = [{"id": 1, "game_id": 1, "ply": 8, "study": "middle/fork", "theme": "Fork", "cls": "blunder"}]
        with mock.patch.object(Practice, "own", return_value=own):
            p = today.plan(self.store)
        self.assertEqual((p["lesson"], p["theme"]), ("middle/fork", "Fork"))

    def test_steps_are_ticked_off(self):
        first = today.plan(self.store)["lesson"]
        part, lesson = first.split("/")
        ideas.result(self.store, part, lesson, True)
        today.lesson_done(self.store, "middle", "wrong-one")
        self.assertEqual(today.left(self.store), 2)
        today.lesson_done(self.store, part, lesson)
        self.assertEqual(today.plan(self.store)["lesson"], first)  # the plan stays the same all day
        today.done(self.store, "practice")
        today.done(self.store, "practice")
        self.assertEqual(today.left(self.store), 0)
        self.assertRaises(ValueError, today.done, self.store, "nonsense")
        old = today.plan(self.store) | {"day": "2020-01-01"}
        self.store.set_setting("today", json.dumps(old))
        self.assertNotEqual(today.plan(self.store)["lesson"], first)  # tomorrow brings another lesson

    def test_weakest_spot_first(self):
        own = [{"game_id": 1, "study": "middle/fork", "theme": "Fork", "cls": "inaccuracy"}, {"game_id": 2, "study": "middle/scan", "theme": "Hanging piece", "cls": "blunder"},
               {"game_id": 2, "study": None, "theme": "Positional", "cls": "blunder"}]
        self.assertEqual(today.weak_spots(own), [("middle/scan", "Hanging piece"), ("middle/fork", "Fork")])


if __name__ == "__main__":
    unittest.main()
