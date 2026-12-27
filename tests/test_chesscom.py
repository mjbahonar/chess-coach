"""Fetching games from chess.com, without using the internet."""
import io
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coach import chesscom, online
from coach.motifs import enrich

BASE = "https://api.chess.com/pub/player/me/games"


def game(n, rules="chess"):
    return {"rules": rules, "pgn": f'[White "Me"]\n[Black "p{n}"]\n\n1. e4 *'}


class Fetch(unittest.TestCase):
    def setUp(self):
        self.pages = {f"{BASE}/archives": {"archives": [f"{BASE}/2026/10", f"{BASE}/2026/11", f"{BASE}/2026/12"]},
                      f"{BASE}/2026/12": {"games": [game(4), game(5, "chess960"), game(6)]},
                      f"{BASE}/2026/11": {"games": [game(2), game(3)]}, f"{BASE}/2026/10": {"games": [game(1)]}}
        self.asked = []

        def ask(url):
            import json
            self.asked.append(url)
            if url not in self.pages:
                raise urllib.error.HTTPError(url, 404, "", {}, None)
            return io.BytesIO(json.dumps(self.pages[url]).encode())
        p = mock.patch.object(chesscom.downloads, "ask", ask)
        p.start()
        self.addCleanup(p.stop)

    def test_newest_first_without_variants(self):
        text, user = chesscom.fetch("https://www.chess.com/member/Me", 3)
        self.assertEqual(user, "Me")
        self.assertEqual([line[8:10] for line in text.split("\n") if line.startswith("[Black")], ["p6", "p4", "p3"])
        self.assertNotIn(f"{BASE}/2026/10", self.asked)  # enough games already

    def test_errors_are_readable(self):
        self.assertRaisesRegex(ValueError, "no such player", chesscom.fetch, "nobody", 5)
        self.assertRaisesRegex(ValueError, "Enter a chess.com", chesscom.fetch, "../../x", 5)
        with mock.patch.object(chesscom.downloads, "ask", side_effect=OSError):
            self.assertRaisesRegex(ValueError, "Could not reach", chesscom.fetch, "me", 5)

    def link(self, **more):
        """chess.com's answer for one game: 1. e4 e5 2. Nf3, unless told otherwise."""
        return {"game": {"type": "chess", "isLiveGame": True, "moveList": "mC0Kgv", "moveTimestamps": "1800,1795,1788",
                         "pgnHeaders": {"White": "A", "Black": "B", "Result": "1-0", "Date": "2026.11.03", "TimeControl": "180"}} | more}

    def test_a_single_game_by_link(self):
        self.pages["https://www.chess.com/callback/live/game/77777"] = self.link()
        for link in ("https://www.chess.com/game/live/77777", "chess.com/live/game/77777?move=2", "https://www.chess.com/game/77777", "https://www.chess.com/analysis/game/live/77777/review"):
            text, user = chesscom.fetch(link, 5)
            self.assertIsNone(user)
            self.assertIn("1. e4 { [%clk 0:03:00] } 1... e5 { [%clk 0:02:59.5] } 2. Nf3", text)
            self.assertIn('[White "A"]', text)

    def test_a_daily_game_and_a_promotion(self):
        fen = "7k/P7/8/8/8/8/8/K7 w - - 0 1"
        self.pages["https://www.chess.com/callback/daily/game/88888"] = self.link(isLiveGame=False, moveList="W~", moveTimestamps="1,2", pgnHeaders={"White": "A", "Black": "B", "SetUp": "1", "FEN": fen})
        text = chesscom.fetch("https://www.chess.com/game/88888", 1)[0]  # not a live game, so the daily ones are asked too
        self.assertIn("1. a8=Q+", text)
        self.assertNotIn("%clk", text)

    def test_links_that_do_not_work(self):
        self.pages["https://www.chess.com/callback/live/game/77777"] = self.link(type="chess960")
        self.pages["https://www.chess.com/callback/live/game/77778"] = self.link(moveList="mCmC")
        self.pages["https://www.chess.com/callback/live/game/77779"] = {"error": 1}
        for number, message in ((77777, "variant"), (77778, "could not be read"), (77779, "could not be read"), (77780, "no such game")):
            self.assertRaisesRegex(ValueError, message, chesscom.fetch, f"https://www.chess.com/game/live/{number}", 1)

    def test_a_link_with_words_around_it(self):
        self.pages["https://www.chess.com/callback/live/game/77777"] = self.link()
        self.assertIn("1. e4", online.by_link("Look at this game: A vs B - https://www.chess.com/live/game/77777"))
        self.assertIsNone(online.by_link('[Site "https://lichess.org/abcdefgh"]\n\n1. e4 *'))
        self.assertIsNone(online.by_link("1. e4 e5 https://lichess.org/abcdefgh"))
        self.assertRaisesRegex(ValueError, "does not lead", online.by_link, "https://www.chess.com/news/view/x")

    def test_games_of_another_player(self):
        r = online.latest("chesscom", "me", 2)
        self.assertEqual((r["user"], [g["black"] for g in r["games"]], r["games"][0]["last"]), ("me", ["p6", "p4"], "e2e4"))
        self.assertRaisesRegex(ValueError, "Choose", online.latest, "x", "me", 2)

    def test_opening_name(self):
        pgn = '[ECOUrl "https://www.chess.com/openings/Four-Knights-Game-4.g3"]\n\n1. e4 *'
        self.assertEqual(enrich({"pgn": pgn, "analysis": None})["info"]["Opening"], "Four Knights Game")


if __name__ == "__main__":
    unittest.main()
