"""Games against Stockfish, and the reasons given for wrong answers."""
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess
import chess.pgn

from coach import engine as eng
from coach import play
from coach.motifs import times
from coach.quiet import purpose
from coach.store import Store


class Rules(unittest.TestCase):
    def test_ends(self):
        mate = play.state(play.setup("", ["f2f3", "e7e5", "g2g4", "d8h4"]))
        self.assertEqual((mate["over"]["result"], mate["over"]["text"], mate["legal"]), ("0-1", "Checkmate", []))
        shuffle = ["g1f3", "g8f6", "f3g1", "f6g8"] * 2
        self.assertIn("three times", play.state(play.setup("", shuffle))["over"]["text"])
        self.assertRaises(ValueError, play.setup, "", ["e2e5"])
        self.assertRaises(ValueError, play.setup, "8/8/8/8/8/8/8/8 w - - 0 1", [])

    def test_impossible_positions_say_why(self):
        for fen, why in {"8/8/8/8/8/8/8/4K3 w - - 0 1": "Black needs a king.", "4k3/8/8/8/8/8/8/8 w - - 0 1": "White needs a king.",
                         "4k3/8/8/8/8/8/8/3KK3 w - - 0 1": "only one king", "P3k3/8/8/8/8/8/8/4K3 w - - 0 1": "first or the last rank",
                         "4k3/8/8/8/8/8/8/4RK2 w - - 0 1": "not to move is in check", "4k3/8/8/8/8/8/8/4K3 w K - 0 1": "Castling needs",
                         "4k3/8/8/8/8/P7/PPPPPPPP/4K3 w - - 0 1": "at most 8 pawns"}.items():
            with self.assertRaisesRegex(ValueError, why):
                play.setup(fen, [])

    def test_two_players(self):
        names = play.read_names({"white": "  Sara   K ", "black": ""})
        self.assertEqual(names, {"white": "Sara K", "black": "Black"})
        board = play.setup("", ["e2e4", "e7e5", "g1f3"])
        self.assertEqual(play.ended_by_players(board, 1), {"result": "1-0", "text": "Black resigned"})
        self.assertEqual(play.ended_by_players(board, 2)["result"], "1/2-1/2")
        head = play.pgn(board, "white", play.PAIR, "Me", "1-0", None, names).headers
        self.assertEqual((head["White"], head["Black"], head["Event"]), ("Sara K", "Black", "Game for two"))

    def test_pgn_from_a_position(self):
        fen = "4k3/8/8/8/8/8/4P3/4K3 b - - 0 30"
        g = play.pgn(play.setup(fen, ["e8d7", "e2e4"]), "white", "Casual", "Me", "*")
        self.assertEqual((g.headers["White"], g.headers["FEN"], g.board().fen()), ("Me", fen, fen))
        self.assertEqual(len(eng.read_games(str(g))), 1)


    def test_times_are_kept(self):
        g = play.pgn(play.setup("", ["e2e4", "e7e5", "g1f3"]), "white", "Casual", "Me", "*", [0, 2.5, 61])
        self.assertEqual([t for t, _ in times(chess.pgn.read_game(io.StringIO(str(g))))], [0, 2.5, 61])
        clocked = '[TimeControl "180+2"]\n\n1. e4 {[%clk 0:03:00]} e5 {[%clk 0:03:00]} 2. Nf3 {[%clk 0:02:52]} *'
        self.assertEqual(times(chess.pgn.read_game(io.StringIO(clocked))), [(2, 180), (2, 180), (10, 172)])
        self.assertEqual(times(chess.pgn.read_game(io.StringIO("1. e4 e5 *"))), [(None, None)] * 2)
        self.assertEqual(play.read_times([1, 2.04], 2), [1, 2.0])
        for bad in (None, [1], [1, "2"], [1, -1], [1, float("nan")]):
            self.assertIsNone(play.read_times(bad, 2))

    def test_clock_times_reach_games_already_saved(self):
        plain = "[White \"A\"]\n[Black \"B\"]\n\n1. e4 e5 *"
        with tempfile.TemporaryDirectory() as folder:
            store = Store(Path(folder) / "t.db")
            first = store.add_game(eng.read_games(plain)[0], "white", "quick")
            again = store.add_game(eng.read_games(plain.replace("e4", "e4 {[%clk 0:03:00]}"))[0], "auto", "quick")
            self.assertEqual((first, again), ((1, True), (1, False)))
            self.assertIn("[%clk 0:03:00]", store.game(1)["pgn"])
            store.close()

    def test_lichess_games_get_their_real_times(self):
        def pgn(site, moves):
            return f'[Site "{site}"]\n[White "A"]\n[Black "B"]\n[TimeControl "180+0"]\n\n{moves} *'
        with tempfile.TemporaryDirectory() as folder:
            store, asked = Store(Path(folder) / "t.db"), []
            store.add_game(eng.read_games(pgn("https://lichess.org/abcdefgh", "1. e4 e5"))[0], "white", "quick")
            store.add_game(eng.read_games(pgn("https://lichess.org/game/ijklmnop", "1. d4 d5"))[0], "white", "quick")
            store.add_game(eng.read_games(pgn("Tehran", "1. c4 c5"))[0], "white", "quick")

            def get(ids):
                asked.append(sorted(ids))
                return pgn("https://lichess.org/abcdefgh", "1. e4 {[%clk 0:03:00]} e5 {[%clk 0:02:58]}") + "\n\n" \
                    + pgn("https://lichess.org/ijklmnop", "1. a4 {[%clk 0:03:00]} d5")
            self.assertEqual(store.add_times(get), 1)
            self.assertEqual(asked, [["abcdefgh", "ijklmnop"]])
            self.assertIn("0:02:58", store.game(1)["pgn"])
            self.assertNotIn("%clk", store.game(2)["pgn"])  # other moves: left alone
            store.close()

    def test_quiet_moves_have_words(self):
        def says(fen, san):
            b = chess.Board(fen)
            return purpose(b, b.parse_san(san))
        self.assertIn("open d-file", says("4k3/8/8/8/8/8/8/R3K3 w - - 0 1", "Rd1"))
        self.assertIn("escape square", says("5rk1/5ppp/8/8/8/8/8/R5K1 b - - 0 1", "h6"))
        self.assertEqual(says("4k3/1b6/8/8/8/8/5P2/4K2R w - - 0 1", "f3"), "Blocks the line from the bishop on b7 to the rook on h1.")

    def test_clock(self):
        board = play.setup("8/8/8/4k3/8/8/8/3QK3 w - - 0 1", [])
        self.assertEqual(play.out_of_time(board, "black")["result"], "1-0")
        self.assertEqual(play.out_of_time(board, "white")["result"], "1/2-1/2")  # a lone king cannot win
        self.assertIsNone(play.read_clock(None))
        self.assertEqual(play.read_clock({"white": 60, "black": 5.55, "inc": 3})["white"], 60)
        for bad in ({}, {"white": "x", "black": 1, "inc": 0}, {"white": float("nan"), "black": 1, "inc": 0}):
            self.assertRaises(ValueError, play.read_clock, bad)

    def test_starts(self):
        for s in play.starts():
            play.setup(s["fen"], s["moves"])


@unittest.skipUnless(eng.find_engine(), "no Stockfish")
class Engine(unittest.TestCase):
    def test_every_level_moves(self):
        board = play.setup("", ["e2e4"])
        for level in play.LEVELS:
            self.assertIn(play.reply(board, level), board.legal_moves, level)

    def test_wrong_answer_is_explained_without_the_solution(self):
        fen = "r1bqkbnr/pppp1ppp/2n5/4p2Q/4P3/8/PPPP1PPP/RNB1KBNR w KQkq - 2 3"
        why = eng.judge(fen, "h5e5", "f1c4")["why"]
        self.assertIn("loses", why["title"])
        self.assertEqual(why["line"][0]["san"], "Nxe5")
        self.assertNotIn("Bc4", str([why["title"], why["text"], why["points"]]))

    def test_endgames_can_be_won(self):
        for name, fen in play.ENDGAMES.items():
            # a short search undervalues some of these (two bishops: about 290), but none is near a draw
            self.assertGreater(eng.standings([play.setup(fen, [])])[0]["cp"], 200, name)

    def test_evaluations_follow_the_moves(self):
        moves = ["e2e4", "e7e5", "d1h5", "b8c6", "h5e5"]  # the last one gives the queen away
        out = play.evals("", moves, 0, None)
        self.assertEqual(len(out), 6)
        self.assertEqual(out[-1]["cls"], "blunder")
        self.assertEqual(len({x["fen"] for x in out}), len(out))  # the chart needs them for the parts of the game
        self.assertEqual(play.evals("", moves, 5, out[4]["win"])[0]["cls"], "blunder")
        for bad in (-1, 7, "1", None, True):
            self.assertRaises(ValueError, play.evals, "", moves, bad, None)

    def test_comment(self):
        moves = ["e2e4", "e7e5", "d1h5", "b8c6", "h5e5", "c6e5"]
        bad = play.comment("", moves, 5)
        self.assertEqual((bad["san"], bad["cls"]), ("Qxe5+", "blunder"))
        self.assertTrue(bad["why"]["title"] and bad["reply_line"][0]["text"] and bad["best_line"][0]["text"])
        good = play.comment("", moves, 6)
        self.assertEqual((good["cls"], good["motifs"][0]["tag"], "why" in good), ("best", "Recapture", False))
        for number in (0, 7, "1", None, True):
            self.assertRaises(ValueError, play.comment, "", moves, number)

    def test_finds_the_best_move_itself(self):
        fen = "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"
        self.assertEqual(play.hint(chess.Board(fen)), {"uci": "a1a8", "san": "Ra8#"})
        self.assertTrue(eng.judge(fen, "a1a8")["right"])
        hangs = "r1bqkbnr/pppp1ppp/2n5/4p2Q/4P3/8/PPPP1PPP/RNB1KBNR w KQkq - 2 3"
        self.assertEqual(eng.judge(hangs, "h5e5")["why"]["cls"], "blunder")

    def test_missed_mate_does_not_name_it(self):
        why = eng.judge("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "h2h3", "a1a8")["why"]
        self.assertEqual((why["theme"], why["text"]), ("Missed mate", ""))


if __name__ == "__main__":
    unittest.main()
