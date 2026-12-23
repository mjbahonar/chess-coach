"""Fetching games from chess.com, without using the internet."""
import io
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coach import chesscom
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

    def test_opening_name(self):
        pgn = '[ECOUrl "https://www.chess.com/openings/Four-Knights-Game-4.g3"]\n\n1. e4 *'
        self.assertEqual(enrich({"pgn": pgn, "analysis": None})["info"]["Opening"], "Four Knights Game")


if __name__ == "__main__":
    unittest.main()
