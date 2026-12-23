"""The finer grades: brilliant, great, excellent, book and missed chances."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess

from coach import ranks


def analysis(sans, wins, cls, fen=chess.STARTING_FEN, second=None):
    """`wins` are White's chances, starting with the position before the first move."""
    board, plies = chess.Board(fen), []
    for i, san in enumerate(sans.split()):
        move = board.push_san(san)
        plies.append({"uci": move.uci(), "win": wins[i + 1], "cls": cls[i], **({"second": second[i]} if second and second[i] is not None else {})})
    return {"start": {"fen": fen, "win": wins[0]}, "plies": plies}


def names(a):
    ranks.add_ranks(a)
    return [p["rank"] for p in a["plies"]]


class Ranks(unittest.TestCase):
    def test_book_ends_at_the_first_unknown_move(self):
        self.assertEqual(names(analysis("e4 e5 Nf3 Nc6 Bc4 a6 a4", [50] * 8, ["best"] * 7))[:5], ["book"] * 5)
        self.assertEqual(names(analysis("e4 e5 Ke2 Ke7", [50, 50, 50, 30, 50], ["best", "best", "blunder", "blunder"])), ["book", "book", "blunder", "blunder"])

    def test_mate_is_not_called_book(self):
        self.assertEqual(names(analysis("f3 e5 g4 Qh4#", [50, 45, 45, 2, 2], ["good", "best", "blunder", "best"]))[-1], "best")

    def test_missed_chance(self):
        a = analysis("a4 h5 a5 h4", [50, 30, 45, 45, 45], ["blunder", "mistake", "best", "best"])
        ranks.add_ranks(a)
        self.assertEqual([p.get("miss", False) for p in a["plies"]], [False, True, False, False])
        a = analysis("a4 h5", [50, 30, 90], ["blunder", "blunder"])  # worse than before the gift: a plain blunder
        ranks.add_ranks(a)
        self.assertNotIn("miss", a["plies"][1])

    def test_great_needs_a_clear_gap(self):
        fen = "4k3/8/8/8/8/8/4P3/4K3 w - - 0 1"
        for second, name in ((40, "great"), (60, "best"), (None, "best")):
            self.assertEqual(names(analysis("Kd2", [62, 62], ["best"], fen, [second])), [name])

    def test_brilliant_is_a_sound_sacrifice(self):
        fen = "r1bq1rk1/pppn1ppp/4pn2/8/3P4/2PB1N2/PP3PPP/R1BQ1RK1 w - - 0 1"  # Bxh7+ gives a bishop for a pawn
        self.assertEqual(names(analysis("Bxh7+", [70, 70], ["best"], fen, [55])), ["brilliant"])
        self.assertEqual(names(analysis("Bxh7+", [97, 97], ["best"], fen, [96])), ["best"])  # everything wins
        self.assertEqual(names(analysis("Bxh7+", [70, 30], ["blunder"], fen)), ["blunder"])

    def test_excellent_and_good(self):
        fen = "4k3/8/8/8/8/8/4P3/4K3 w - - 0 1"
        self.assertEqual([names(analysis("Kd2", [62, w], ["good"], fen))[0] for w in (61, 58)], ["excellent", "good"])

    def test_probe_asks_only_where_it_matters(self):
        a, asked = analysis("e4 d5 exd5 Qxd5", [50, 50, 50, 50, 50], ["best", "good", "best", "best"]), []
        ranks.probe(None, a, lambda e, b, m: asked.append(m.uci()) or 30)
        self.assertEqual((asked[0], a["probed"], a["plies"][0]["second"]), ("e2e4", 1, 30))
        self.assertNotIn("d7d5", asked)  # not the best move
        self.assertNotIn("d8d5", asked)  # only takes back


if __name__ == "__main__":
    unittest.main()
