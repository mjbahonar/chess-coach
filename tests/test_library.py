"""All openings, endgame drills and the filters of the report card."""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import chess

from coach import downloads as dl
from coach import endgames, library, openings, paths, report
from coach.store import Store
from test_openings import Base, game
from test_system import Downloading, Temp

NAMES = "eco\tname\tpgn\nB00\tKing's Pawn Game\t1. e4\nB20\tSicilian Defense\t1. e4 c5\nB27\tSicilian Defense: Old\t1. e4 c5 2. Nf3\n"


def games(count, moves="1. e4 { [%eval 0.2] } 1... c5 2. Nf3 d6 3. d4 cxd4", result="1-0", rating=1900, event="Rated Blitz game"):
    return [f'[Event "{event}"]', f'[WhiteElo "{rating}"]', f'[BlackElo "{rating}"]', f'[Result "{result}"]', "", f"{moves} {result}", ""] * count


class Library(Temp):
    def setUp(self):
        super().setUp()
        paths.OPENINGS.mkdir(parents=True)
        library.build(NAMES, games(6) + games(3, "1. d4 d5", "0-1", 900) + games(9, event="Rated Bullet game"), "2026-11")
        self.store = Store(self.home / "t.db")
        self.addCleanup(self.store.close)

    def test_counts_and_bands(self):
        self.assertEqual(library.about(), {"month": "2026-11", "games": 9, "lines": 3})
        every = library.explore(chess.Board())
        self.assertEqual([(m["san"], m["white"], m["black"]) for m in every["moves"]], [("e4", 6, 0), ("d4", 0, 3)])
        self.assertEqual([m["san"] for m in library.explore(chess.Board(), 0)["moves"]], ["d4"])

    def test_every_line_can_be_learned_with_both_colours(self):
        for name in ("King's Pawn Game", "Sicilian Defense"):
            for line in library.family(name, {})["lines"]:
                for color in ("white", "black"):
                    if color in line:
                        d = openings.drill(self.store, line[color]["key"])
                        self.assertEqual(d["color"], color)
                        self.assertEqual([s["uci"] for s in d["steps"]][:len(line["moves"].split(","))], line["moves"].split(","))

    def test_short_lines_go_on_and_say_so(self):
        d = openings.drill(self.store, library.key("black", "e2e4,c7c5"))
        self.assertEqual((d["named"], len(d["steps"])), (2, 6))

    def test_learning_is_remembered(self):
        key = library.key("white", "e2e4,c7c5")
        openings.keep(self.store, key, True)
        fam = next(f for f in library.families({r["key"]: r for r in self.store.all("SELECT * FROM drills")}) if f["name"] == "Sicilian Defense")
        self.assertEqual((fam["lines"], fam["learned"]), (2, 1))

    def test_made_up_keys(self):
        for key in ("all/white/e2e5", "all/red/e2e4", "all/white/a2a3", "all/white/' OR 1"):
            with self.assertRaises(ValueError):
                library.find(key)


class Endgames(unittest.TestCase):
    def test_lessons_are_sound(self):
        for t in endgames.TOPICS:
            board = chess.Board(t["fen"])
            self.assertTrue(board.is_valid(), t["id"])
            self.assertEqual("white" if board.turn else "black", t["color"], t["id"])
            self.assertIn(t["goal"], ("mate", "progress", "draw"))

    @unittest.skipUnless(endgames.ready(), "the endgame tables are not downloaded")
    def test_values_match_the_goals(self):
        for t in endgames.TOPICS:
            for fen in (t["fen"], endgames.start(t["id"])["start"]):
                self.assertEqual(endgames.value(chess.Board(fen), t["color"] == "white"), 0 if t["goal"] == "draw" else 2, (t["id"], fen))

    @unittest.skipUnless(endgames.ready(), "the endgame tables are not downloaded")
    def test_a_slip_is_caught_and_the_best_move_wins(self):
        body = {"start": "8/8/4k3/8/4K3/8/4P3/8 w - - 0 1", "moves": [], "goal": "progress", "color": "white"}
        board = chess.Board(body["start"])
        for move in board.legal_moves:
            after = board.copy()
            after.push(move)
            self.assertEqual(endgames.step({**body, "move": move.uci()})["ok"], endgames.value(after, True) == endgames.value(board, True))
        s = endgames.start("queen")
        for _ in range(30):
            s = endgames.step({**s, "move": endgames.hint(s)["uci"]})
            if s["over"]:
                break
        self.assertEqual(s["over"], "won")


class NewDownloads(Downloading):
    def put(self, path, data):
        self.files[path] = data, len(data)

    def test_openings(self):
        from compression import zstd
        for c in "abcde":
            self.put(f"/{c}.tsv", NAMES.encode())
        raw = zstd.compress("\n".join(games(8)).encode())
        self.put("/standard/lichess_db_standard_rated_2026-11.pgn.zst", raw)
        self.put("/list", f"{self.base}/standard/lichess_db_standard_rated_2026-11.pgn.zst\n".encode())
        with mock.patch.multiple(dl, OPENING_NAMES=self.base + "/{}.tsv", GAMES_LIST=self.base + "/list",
                                 GAMES_FILE=re.compile(re.escape(self.base) + r"/standard/lichess_db_standard_rated_(\d{4}-\d{2})\.pgn\.zst")):
            self.assertEqual(self.finish("openings")["error"], "")
        self.assertEqual(library.about(), {"month": "2026-11", "games": 8, "lines": 3})
        self.assertEqual([p.name for p in paths.OPENINGS.iterdir()], ["openings.db"])

    def test_damaged_table_is_removed(self):
        for kind, folder in (("w", "wdl"), ("z", "dtz")):
            self.put(f"/{folder}/", f'<a href="KQvK.rtb{kind}">KQvK.rtb{kind}</a>  01-Jan-2020 00:00  8\n'.encode())
            self.put(f"/{folder}/KQvK.rtb{kind}", b"badfile!")
        with mock.patch.object(dl, "TABLES", self.base + "/{}/"):
            self.assertIn("damaged", self.finish("endgames")["error"])
        self.assertEqual(list(paths.TABLES.glob("*")), [])


class ReportCard(Base):
    def setUp(self):
        super().setUp()
        self.add("e4 e5 Nf3 Nc6", bad=(3,))
        self.add("d4 d5", side="black", result="1-0", date="2026.01.02")
        g, _ = game("c4 e5", date="2026.01.03")
        self.fresh, _ = self.store.add_game(g, "white", "normal")

    def test_unanalysed_games_count_for_results_only(self):
        r = report.report(self.store)
        self.assertEqual((r["games"], r["analysed"], r["won"], r["lost"], r["todo"]), (3, 2, 2, 1, [self.fresh] if r["todo"] else []))
        self.assertEqual([f["how"] for f in r["form"]], ["won", "lost", "won"])

    def test_filters(self):
        self.assertEqual(report.report(self.store, color="black")["games"], 1)
        self.assertEqual(report.report(self.store, against="machine")["games"], 0)
        self.assertEqual(report.report(self.store, speed="Bullet")["games"], 0)

    def test_a_game_without_a_date_is_not_recent(self):
        self.add("c4 c5", date="????.??.??")
        self.assertEqual(report.report(self.store)["games"], 4)
        self.assertNotIn("????.??.??", [f["date"] for f in report.report(self.store, days=30)["form"]])

    def test_latest_mistakes(self):
        s, = report.report(self.store)["slips"]
        self.assertEqual((s["san"], s["ply"], s["cls"]), ("Nf3", 3, "blunder"))


if __name__ == "__main__":
    unittest.main()
