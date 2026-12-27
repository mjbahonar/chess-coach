"""Looking lessons, openings and traps up in your own games."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import chess

from coach import found, ideas, spot, traps
from coach.store import Store
from test_system import Temp


def game(sans, result="1-0", start=None):
    board = chess.Board(start) if start else chess.Board()
    head = f'[White "A"]\n[Black "B"]\n[Result "{result}"]\n' + (f'[SetUp "1"]\n[FEN "{start}"]\n' if start else "")
    plies = []
    for san in sans.split():
        move = board.parse_san(san)
        plies.append({"color": "white" if board.turn else "black", "san": san, "uci": move.uci(), "cls": "best", "win": 50.0, "number": board.fullmove_number})
        board.push(move)
        plies[-1]["fen"] = board.fen()
    return f"{head}\n{sans} {result}\n", {"start": {"fen": start or chess.STARTING_FEN, "win": 50.0}, "plies": plies}


class Found(Temp):
    def setUp(self):
        super().setUp()
        self.store = Store(self.home / "t.db")
        self.addCleanup(self.store.close)
        self.n = 0

    def add(self, sans, side="white", result="1-0", start=None):
        pgn, analysis = game(sans, result, start)
        self.n += 1
        self.store.run("INSERT INTO games(key, pgn, white, black, result, date, side, level, status, analysis) VALUES(?,?,'A','B',?,'2026-01-01',?,'normal','done',?)",
                       (str(self.n), pgn, result, side, json.dumps(analysis)))

    def times(self, kind, name):
        r = found.look(self.store, kind, name)
        return {f["kind"]: f["times"] for f in r["facts"] if f["times"]}

    def test_every_lesson_answers_with_and_without_games(self):
        for filled in (False, True):
            for x in ideas.LESSONS:
                r = found.look(self.store, "idea", f"{x['part']}/{x['id']}")
                self.assertEqual(r["checked"], int(filled))
            self.add("e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6")
        self.assertLessEqual(set(found.RULES), {f"{x['part']}/{x['id']}" for x in ideas.LESSONS})

    def spot(self, sans, side="white", start=None):
        self.add(sans, side, start=start)
        return spot.identify(self.store.all("SELECT * FROM games ORDER BY id DESC LIMIT 1")[0])

    def test_a_game_is_named(self):
        for t in traps.TRAPS:
            with self.subTest(t["id"]):
                met = [x for x in self.spot(t["moves"])["traps"] if x["id"] == t["id"]]
                self.assertEqual([(x["fell"], x["color"]) for x in met], [(True, "black" if t["color"] == "white" else "white")])
        avoided = self.spot("e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 h3 Bh5")["traps"]
        self.assertFalse(any(x["fell"] for x in avoided))
        r = self.spot("Kf2 Kf7 Ke3 Ke6 Ke4 Kd6", start="4k3/4p3/8/8/8/8/4P3/4K3 w - - 0 30")
        self.assertEqual([(p["phase"], p["name"]) for p in r["phases"]], [("Endgame", "Pawn endgame")])
        self.assertEqual(self.spot("")["phases"], [])

    def test_kinds_of_middlegame_and_endgame(self):
        kinds = {"r1bqkbnr/ppp2ppp/2n1p3/3pP3/3P4/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 12": "Closed centre", "r1bq1rk1/pp3ppp/2n1pn2/8/3P4/2N2N2/PP3PPP/R1BQ1RK1 w - - 0 12": "Isolated queen's pawn",
                 "r1bq1rk1/ppp2ppp/2n2n2/8/8/2N2N2/PPP2PPP/R1BQ1RK1 w - - 0 12": "Open centre", "2kr1b1r/pppq1ppp/2npbn2/4p3/4P3/2NPBN2/PPPQ1PPP/R4RK1 w - - 0 12": "Kings on opposite sides",
                 "r1b1kbnr/ppp2ppp/2n1p3/3pP3/3P4/2N5/PPP2PPP/R1B1KBNR w KQkq - 0 12": "Middlegame without queens", chess.STARTING_FEN: "Centre not settled yet"}
        for fen, name in kinds.items():
            self.assertEqual(spot.middlegame([chess.Board(fen)] * 6, 0, 6)["name"], name)
        for pieces, name in {("R", "r"): "Rook endgame", ("Q", "q"): "Queen endgame", ("Q", ""): "Queen against pawns", ("N", "b"): "Bishop against knight", ("RN", "r"): "Rooks with bishops or knights", ("QN", "q"): "Endgame with queens and other pieces", ("", ""): "Pawn endgame"}.items():
            b = chess.Board("4k3/4p3/8/8/8/8/4P3/4K3 w - - 0 40")
            for squares, men in ((("a1", "c1"), pieces[0]), (("a8", "c8"), pieces[1])):
                for sq, p in zip(squares, men):
                    b.set_piece_at(chess.parse_square(sq), chess.Piece.from_symbol(p))
            self.assertEqual(spot.endgame_kind(b)[0], name)
        both = {"4kb2/4p3/8/8/8/8/4P3/2B1K3 w - - 0 40": "Bishops of the same colour", "2b1k3/4p3/8/8/8/8/4P3/2B1K3 w - - 0 40": "Bishops of opposite colours"}
        for fen, name in both.items():
            self.assertEqual(spot.endgame_kind(chess.Board(fen))[0], name)
        texts = Path(spot.__file__).parent.parent.joinpath("static/fa.js").read_text(encoding="utf8")
        for name, about, *_ in [*spot.MIDDLE, spot.MIXED]:
            self.assertIn(f'"{name}": ', texts)
            self.assertIn(f'"{about}": ', texts)
        lessons = {f"{x['part']}/{x['id']}" for x in ideas.LESSONS}
        self.assertLessEqual(set(spot.IDEAS), lessons)
        self.assertEqual(set(spot.IDEAS), set(spot.RULES))

    def test_traps_from_both_sides(self):
        t = traps.find("legal")
        self.add(t["moves"], "white")
        self.assertEqual(self.times("trap", "legal"), {"good": 1})
        self.add(t["moves"], "black")
        self.assertEqual(self.times("trap", "legal"), {"good": 1, "bad": 1})
        self.add("e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 dxe5", "black")
        self.assertEqual(self.times("trap", "legal"), {"good": 1, "bad": 1, "seen": 1})
        r = found.look(self.store, "trap", "legal")
        self.assertEqual((r["games"], r["record"]["won"], r["record"]["lost"]), (3, 1, 2))

    def test_openings(self):
        self.add("e4 e5 Nf3 Nc6 Bc4 a5")
        r = found.look(self.store, "opening", "italian")
        self.assertEqual(r["games"], 1)
        self.assertEqual(r["hits"][0]["game"], 1)
        self.add("e4 e5 Nf3 Nc6 Bc4 a5", "black")  # the other side's opening
        self.assertEqual(found.look(self.store, "opening", "italian")["games"], 1)

    def test_positions(self):
        self.add("e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6")
        self.assertEqual(self.times("idea", "opening/castle"), {"good": 1})
        self.add("Kb2 Kb7", start="8/k7/2b5/8/8/8/3B1P2/K7 w - - 0 1", result="1/2-1/2")
        self.assertEqual(self.times("idea", "ending/opposite"), {"seen": 1})
        self.add("Rb2 Rb7", start="8/r1k5/p7/8/8/8/R1K2P2/8 w - - 0 1")
        self.assertEqual(self.times("idea", "ending/rook"), {"seen": 1})
        self.add("Qc7", start="k7/8/1K6/8/8/8/2Q5/8 w - - 0 1", result="1/2-1/2")
        self.assertEqual(self.times("idea", "ending/stalemate"), {"bad": 1})
        self.add("Qg1+ Rxg1 Nf2#", "black", "0-1", "6k1/pb3ppp/1q1p4/8/N7/PP1Q1P1n/6PP/1R3R1K b - - 0 28")
        self.assertEqual(self.times("idea", "middle/smother"), {"good": 1})

    def test_a_change_of_side_counts_at_once(self):
        self.add("e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6")
        self.assertEqual(found.look(self.store, "idea", "opening/castle")["checked"], 1)
        self.store.run("UPDATE games SET side='both'")
        self.assertEqual(found.look(self.store, "idea", "opening/castle")["checked"], 0)

    def test_unknown_names(self):
        for kind, name in (("idea", "middle/nope"), ("idea", ""), ("trap", "x"), ("opening", "x"), ("family", "x"), ("red", "x")):
            self.assertRaises(ValueError, found.look, self.store, kind, name)


if __name__ == "__main__":
    unittest.main()
