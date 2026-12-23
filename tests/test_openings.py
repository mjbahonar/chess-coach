"""Opening practice, the report over all games and the analysis board."""
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess
import chess.pgn

from coach import engine as eng
from coach import openings, play, report
from coach.store import Store


def game(moves, side="white", result="1-0", date="2026.01.01", bad=(), clocks=False):
    """A stored game with a made-up analysis; `bad` lists the plies that were blunders."""
    g = chess.pgn.Game({"White": "Me" if side == "white" else "You", "Black": "You" if side == "white" else "Me", "Result": result, "Date": date, "Opening": "Test Opening: Line"})
    node, plies, board = g, [], chess.Board()
    for i, san in enumerate(moves.split()):
        move = board.push_san(san)
        node = node.add_variation(move)
        if clocks:
            node.set_emt(2 if i + 1 in bad else 20)
        ply = {"ply": i + 1, "color": "black" if board.turn else "white", "number": i // 2 + 1, "san": san, "uci": move.uci(), "fen": board.fen(), "cp": 0, "mate": None, "win": 50.0,
               "cls": "blunder" if i + 1 in bad else "good", "loss": 0, "accuracy": 40.0 if i + 1 in bad else 100.0, "best": None}
        if i + 1 in bad:
            ply["why"] = {"theme": "Fork", "title": "t", "text": "", "better": "", "chance": [60, 30]}
        plies.append(ply)
    return g, {"start": {"fen": chess.STARTING_FEN, "cp": 0, "mate": None, "win": 50.0}, "plies": plies, "summary": {}, "level": "normal"}


class Base(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.folder.name) / "t.db")

    def tearDown(self):
        self.store.close()
        self.folder.cleanup()

    def add(self, moves, side="white", **more):
        g, analysis = game(moves, side, **more)
        game_id, _ = self.store.add_game(g, side, "normal")
        self.store.save_analysis(game_id, analysis)
        return game_id


class Openings(Base):
    def test_the_book_never_has_two_answers(self):
        keys = set()
        for o in openings.build():
            answers = {}
            for line in o["lines"]:
                self.assertNotIn(line["key"], keys)
                keys.add(line["key"])
                board, seen = chess.Board(), set()
                for uci in line["moves"]:
                    seen.add(openings.place(board))
                    if board.turn == (o["color"] == "white"):
                        self.assertEqual(answers.setdefault(openings.place(board), uci), uci, (o["id"], line["name"]))
                    board.push_uci(uci)
                self.assertTrue(any(openings.place(chess.Board(openings.end_of(b)[0])) in seen for b in o["bases"]), line["name"])

    def test_finds_where_a_game_left_the_lines(self):
        openings.choose(self.store, "vs-scandinavian", True)
        mine = self.add("e4 d5 exd5 Qxd5 Nf3")
        theirs = self.add("e4 d5 exd5 e5 dxe6", date="2026.01.02")
        self.add("e4 d5 exd5 Qxd5 Nc3 Qa5 d4", date="2026.01.03")
        self.add("d4 d5", date="2026.01.04")
        self.add("e4 d5 exd5", side="black", date="2026.01.05")
        view = openings.overview(self.store)
        left = {f["game"]: f for f in view["left"]}
        self.assertEqual(set(left), {mine, theirs})
        self.assertEqual((left[mine]["you"], left[mine]["san"], left[mine]["book"], left[mine]["ply"]), (True, "Nf3", ["Nc3"], 5))
        self.assertFalse(left[theirs]["you"])
        self.assertEqual(next(o["games"] for o in view["openings"] if o["id"] == "vs-scandinavian"), 3)

    def test_another_move_order_is_the_same_opening(self):
        line = {"color": "white", "bases": [openings.read_line("d4 d5 Nf3")], "lines": [{"key": "x", "moves": openings.read_line("d4 d5 Nf3 Nf6 c4")}]}
        g = {"id": 1, "white": "", "black": "", "date": "", "side": "white", "moves": openings.read_line("Nf3 d5 d4 Nf6 c4")}
        self.assertEqual(openings.follow(line, g)["ply"], 0)

    def test_repeats_after_a_miss_and_waits_longer_after_success(self):
        key = "italian/0"
        first = openings.result(self.store, key, False)["due"]
        self.assertEqual(openings.result(self.store, key, True)["due"], first)  # before its day
        self.store.run("UPDATE drills SET due='2020-01-01'")
        self.assertEqual(len(openings.due(self.store)), 1)
        self.assertGreater(openings.result(self.store, key, True)["due"], first)
        self.assertRaises(ValueError, openings.result, self.store, "nothing/9", True)

    def test_own_lines(self):
        moves = openings.read_line("e4 c5 Nc3")
        row = openings.add(self.store, " My  Sicilian ", "", "white", moves)
        own = openings.catalogue(self.store)[-1]
        self.assertEqual((own["name"], own["lines"][0]["name"], own["lines"][0]["moves"]), ("My Sicilian", "Line 1", moves))
        steps = openings.drill(self.store, f"own/{row}")["steps"]
        self.assertEqual([s["mine"] for s in steps], [True, False, True])
        self.assertTrue(all(s["text"] for s in steps))
        for bad in (("", "", "white", moves), ("x", "", "white", ["e2e5", "e7e5"]), ("x", "", "both", moves), ("x", "", "white", ["zz", "e7e5"]), ("My Sicilian", "", "white", moves)):
            self.assertRaises(ValueError, openings.add, self.store, *bad)
        openings.remove(self.store, row)
        self.assertFalse(any(o.get("own") for o in openings.catalogue(self.store)))


class Report(Base):
    LONG = "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6 h3 h6 Nbd2 Re8 Nf1 Be6"

    def test_empty(self):
        r = report.report(self.store)
        self.assertEqual((r["games"], r["focus"], r["notes"], r["accuracy"]), (0, None, [], None))

    def test_counts_only_your_moves(self):
        self.add(self.LONG, bad=(13, 15, 14), clocks=True)  # ply 14 is the opponent's
        self.add(self.LONG, side="black", result="1/2-1/2", date="2026.01.02")
        r = report.report(self.store)
        self.assertEqual((r["games"], r["won"], r["draw"], r["lost"]), (2, 1, 1, 0))
        self.assertEqual(r["focus"], {"theme": "Fork", "count": 2, "share": 100, "puzzles": True})
        self.assertEqual((r["phases"][0]["moves"], r["phases"][0]["bad"]), (20, 2))
        self.assertEqual([(s["moves"], s["bad"]) for s in r["speeds"]], [(2, 2), (0, 0), (3, 0), (0, 0)])
        self.assertEqual([o["name"] for o in r["openings"]], ["Test Opening", "Test Opening"])
        self.assertEqual(report.report(self.store, 1)["games"], 1)

    def test_phases(self):
        self.assertEqual(report.phase(chess.STARTING_FEN, 10), "Opening")
        self.assertEqual(report.phase(chess.STARTING_FEN, 11), "Middlegame")
        self.assertEqual(report.phase("4k3/8/8/8/8/8/8/R3K3 w - - 0 1", 5), "Endgame")


class Board(unittest.TestCase):
    def test_reads_positions_and_games(self):
        self.assertEqual(play.read_position("1. e4 e5 *"), {"start": "", "moves": ["e2e4", "e7e5"]})
        self.assertEqual(play.read_position(" 4k3/8/8/8/8/8/8/R3K3 w ")["start"], "4k3/8/8/8/8/8/8/R3K3 w - - 0 1")
        self.assertEqual(play.read_position(chess.STARTING_FEN)["start"], "")
        for bad in ("", "hello", "8/8/8/8/8/8/8/8 w - - 0 1"):
            self.assertRaises(ValueError, play.read_position, bad)

    @unittest.skipUnless(eng.find_engine(), "Stockfish is not installed")
    def test_best_lines(self):
        board = chess.Board("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
        found = eng.best_lines(board)
        self.assertEqual((len(found), found[0]["line"][0]["san"], found[0]["mate"]), (3, "Ra8#", 1))
        board.push_san("Ra8#")
        self.assertEqual(eng.best_lines(board), [])


if __name__ == "__main__":
    unittest.main()
