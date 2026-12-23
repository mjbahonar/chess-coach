"""The history of games against Stockfish and of puzzles."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess

from coach import history, play, practice
from coach import engine as eng
from coach.store import Store


def puzzle(i):
    return {"id": f"p{i}", "fen": chess.STARTING_FEN, "last": "e7e5", "moves": ["e2e4", "e7e5", "g1f3"], "rating": 1100, "themes": ["fork"]}


class History(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.folder.name) / "t.db")

    def tearDown(self):
        self.store.close()
        self.folder.cleanup()

    def keep(self, moves, key="game-one", base=0, **more):
        board = play.setup("", moves.split())
        history.keep_game(self.store, key, board, "", play.state(board), {"color": "white", "level": "Casual", **more}, base)

    def test_a_game_is_kept_from_your_first_move_and_updated(self):
        self.keep("")
        self.keep("e2e4 e7e5", base=2)  # an opening set up beforehand is not a game yet
        self.assertEqual(history.games(self.store), [])
        self.keep("e2e4")
        self.keep("e2e4 e7e5")
        self.keep("f2f3 e7e5 g2g4 d8h4", key="game-two")
        self.keep("e2e4", key="bad key!")
        found = {g["key"]: g for g in history.games(self.store)}
        self.assertEqual(set(found), {"game-one", "game-two"})
        self.assertEqual((found["game-one"]["moves"], found["game-one"]["result"]), (["e2e4", "e7e5"], "*"))
        self.assertEqual(found["game-two"]["result"], "0-1")
        self.keep("e2e4 e7e5", resigned=True)
        self.assertEqual({g["key"]: g["result"] for g in history.games(self.store)}["game-one"], "0-1")

    def test_a_game_for_two_is_kept_with_its_names(self):
        board, names = play.setup("", ["e2e4"]), {"white": "Sara", "black": "Ali"}
        over = {"over": play.ended_by_players(board, 2)}
        history.keep_game(self.store, "game-pair", board, "", play.state(board) | over, {"color": "white", "level": play.PAIR, "names": names, "resigned": 2}, 0)
        g = history.games(self.store)[0]
        self.assertEqual((g["names"], g["result"], g["reason"], g["resigned"]), (names, "1/2-1/2", "Draw agreed", 2))

    def test_the_link_to_the_analysis_lasts_until_the_game_changes(self):
        self.keep("e2e4")
        self.store.add_game(eng.read_games("1. e4 *")[0], "white", "quick")
        self.store.run("UPDATE matches SET game_id=1")
        self.keep("e2e4")
        self.assertEqual(history.games(self.store)[0]["game_id"], 1)
        self.store.run("DELETE FROM games")
        self.assertIsNone(history.games(self.store)[0]["game_id"])

    def test_puzzles_and_runs(self):
        p = practice.Practice(self.store)
        with mock.patch.object(practice, "ladder", lambda level, count, theme: [puzzle(i) for i in range(60)]):
            p.rush("storm")
        p.rush_done("storm", [f"p{i}" for i in range(50)], ["p55"])
        p.result("lichess:p55", True, 4)
        first = history.puzzles(self.store)
        self.assertEqual((first["total"], first["solved"], first["seconds"], first["more"], len(first["items"])), (52, 51, 4, True, 48))
        self.assertEqual((first["items"][0]["puzzle"], first["items"][0]["seconds"], first["items"][1]["mode"]), ("p55", 4, "storm"))
        rest = history.puzzles(self.store, before=first["items"][-1]["id"])
        self.assertEqual((len(rest["items"]), rest["more"], rest["runs"]), (4, False, []))
        self.assertEqual([r["puzzle"] for r in history.puzzles(self.store, "missed")["items"]], ["p55"])
        self.assertEqual([(r["mode"], r["score"], r["missed"]) for r in first["runs"]], [("storm", 50, 1)])
        self.assertEqual(p.open_shown("p3", "mix")[0]["id"], "p3")
        self.assertEqual(p.overview()["due"], 0)

    def test_own_mistakes_show_the_position(self):
        self.store.add_game(eng.read_games("1. e4 e5 2. Qh5 *")[0], "white", "quick")
        self.store.save_analysis(1, {"start": {"fen": chess.STARTING_FEN}, "plies": [
            {"fen": "one", "uci": "e2e4"}, {"fen": "two", "uci": "e7e5"},
            {"fen": "three", "uci": "d1h5", "ply": 3, "number": 2, "color": "white", "san": "Qh5", "cls": "mistake",
             "why": {"theme": "Fork", "title": "", "text": "", "better": ""}}]})
        for key in ("game:1:3", "game:7:3"):  # the second game was deleted
            self.store.run("INSERT INTO answers(day, key, right) VALUES('2026-01-01',?,1)", (key,))
        gone, own = history.puzzles(self.store)["items"]
        self.assertNotIn("fen", gone)
        self.assertEqual((own["fen"], own["last"], own["mistake"], own["cls"]), ("two", "e7e5", 1, "mistake"))

    def test_older_databases_get_the_new_columns(self):
        path = Path(self.folder.name) / "old.db"
        db = sqlite3.connect(path)
        db.execute("CREATE TABLE answers (day TEXT NOT NULL, key TEXT, theme TEXT, right INTEGER NOT NULL, level INTEGER)")
        db.execute("INSERT INTO answers VALUES('2026-01-01','lichess:x','Fork',1,1000)")
        db.commit()
        db.close()
        store = Store(path)
        self.assertEqual(history.puzzles(store)["items"][0]["at"], None)
        store.close()


if __name__ == "__main__":
    unittest.main()
