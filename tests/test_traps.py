"""The opening traps, and practising everything that was learned."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chess

from coach import ideas, learned, openings, today, traps
from coach.practice import Practice
from coach.store import Store


class Traps(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.folder.name) / "t.db")
        self.say = ideas.words(self.store)

    def tearDown(self):
        self.store.close()
        self.folder.cleanup()

    def test_every_trap_can_be_played(self):
        self.assertEqual(len({t["id"] for t in traps.TRAPS}), len(traps.TRAPS))
        self.assertGreaterEqual(min(sum(t["color"] == c for t in traps.TRAPS) for c in ("white", "black")), 10)
        for t in traps.TRAPS:
            with self.subTest(t["id"]):
                victim = chess.BLACK if t["color"] == "white" else chess.WHITE
                self.assertEqual(traps.stand(t, t["bad"]).turn, victim)
                q = traps.guard(t, self.say)
                self.assertEqual(traps.stand(t, t["guard"]).turn, victim)
                self.assertTrue(q["right"])
                self.assertNotIn(q["wrong"], q["right"])
                end = chess.Board(openings.end_of(traps.line(t))[0])
                self.assertEqual(end.is_checkmate(), t["moves"].endswith("#"))
                self.assertTrue(all(len(t[k]) == 2 and all(t[k]) for k in ("name", "how", "avoid")))

    def test_how_a_trap_is_avoided(self):
        """The arrows lead up to the question, and a wrong answer shows how the trap ends."""
        for t in traps.TRAPS:
            with self.subTest(t["id"]):
                q = traps.guard(t, self.say)
                self.assertEqual((q["lead"][-1]["fen"], q["fall"][0]["uci"]), (q["fen"], q["wrong"]))
                self.assertEqual(len(q["lead"]) + len(q["fall"]), len(t["moves"].split()))
                self.assertEqual(traps.victim(t)["fen"], q["fen"])
        first = learned.overview(self.store)["guards"]
        self.assertEqual({g["color"] for g in first}, {"white", "black"})
        openings.result(self.store, f"guard/{first[0]['id']}", True)
        after = learned.overview(self.store)
        self.assertNotIn(first[0]["id"], [g["id"] for g in after["guards"]])
        self.assertEqual(after["guarded"]["done"], 1)

    def test_both_halves_are_practised(self):
        d = openings.drill(self.store, "trap/legal")
        self.assertEqual((d["color"], d["trap"]["bad"], d["steps"][-1]["san"]), ("white", 10, "Nd5#"))
        openings.result(self.store, "trap/legal", True)
        openings.result(self.store, "guard/legal", False)
        t = next(t for t in traps.overview(self.store, self.say) if t["id"] == "legal")
        self.assertEqual((t["spring"]["box"], t["guard"]["box"]), (1, 0))
        with self.assertRaises(ValueError):
            openings.result(self.store, "trap/nope", True)

    def test_everything_learned_can_be_practised_again(self):
        ideas.result(self.store, "middle", "fork", True)
        for key in ("italian/0", "trap/legal", "guard/legal", "end/two-rooks"):
            openings.keep(self.store, key, True)
        openings.keep(self.store, "own/99", True)  # a line that was deleted
        found = learned.items(self.store)
        self.assertEqual({x["kind"] for x in found} - {"end"}, {"idea", "line", "trap", "guard"})
        self.assertNotIn("own/99", [x["key"] for x in found])
        self.assertEqual(learned.due(self.store), [])
        self.store.run("UPDATE drills SET due='2020-01-01'")
        self.assertEqual(openings.due(self.store), ["italian/0", "own/99"])  # traps are not opening courses
        self.assertEqual(len(learned.due(self.store)), len(found))
        self.assertGreater(Practice(self.store).overview()["learned"], 0)
        step = next(s for s in today.overview(self.store)["steps"] if s["id"] == "learned")
        self.assertFalse(step["done"])
        for key in step["keys"]:
            openings.keep(self.store, key, True)
        self.assertTrue(next(s for s in today.overview(self.store)["steps"] if s["id"] == "learned")["done"])

    def test_learn_overview(self):
        o = learned.overview(self.store)
        self.assertEqual([p["id"] for p in o["parts"]], list(learned.PARTS))
        self.assertEqual([x["part"] for x in o["next"]], ["opening", "traps", "middle", "ending"])
        before = o["next"][1]["id"]
        openings.keep(self.store, f"trap/{before}", True)
        o = learned.overview(self.store)
        self.assertNotEqual(o["next"][1]["id"], before)
        self.assertEqual((o["learned"], o["parts"][1]["bars"][0]["done"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
