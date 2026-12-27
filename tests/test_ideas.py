"""The guided lessons: every move is legal, every text has both languages, and answers are remembered."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import chess

from coach import endgames, ideas, openings
from coach.ideas import LESSONS
from coach.ideas_book import PLANS
from coach.practice import BROWSE, Practice, named
from coach.store import Store
from test_system import Temp


class Ideas(Temp):
    def setUp(self):
        super().setUp()
        self.store = Store(self.home / "t.db")
        self.addCleanup(self.store.close)

    def test_every_lesson_plays_in_both_languages(self):
        for lang in ("en", "fa"):
            self.store.set_setting("lang", lang)
            for x in LESSONS:
                d = ideas.lesson(self.store, x["part"], x["id"])
                self.assertTrue(d["steps"] and d["quiz"], x["id"])
                for s in d["steps"]:
                    self.assertTrue(chess.Board(s["fen"]).is_valid(), x["id"])
                    self.assertTrue(all(len(a) == 4 and a[:2] in chess.SQUARE_NAMES and a[2:] in chess.SQUARE_NAMES for a in s["arrows"]), (x["id"], s["arrows"]))
                for q in d["quiz"]:
                    self.assertLessEqual(set(q["right"]), set(q["legal"]))
                self.assertGreaterEqual(len(d["quiz"]), 2, x["id"])
                texts = [d["hello"], d["slip"], d["next"]["name"], d["name"], d["about"], d["remember"], *(s["text"] for s in d["steps"]), *(q[k] for q in d["quiz"] for k in ("task", "why"))]
                for t in texts:
                    self.assertEqual(any("\u0600" <= c <= "\u06ff" for c in t), lang == "fa", t)

    def test_every_course_has_a_plan(self):
        self.assertEqual({o["id"] for o in openings.BOOK}, set(PLANS))
        self.assertTrue(all(len(p) == 3 and all(len(t) == 2 for t in p) for p in PLANS.values()))
        self.assertEqual(len(openings.overview(self.store)["openings"][0]["plan"]), 3)

    def test_answers_come_back_in_their_own_part(self):
        ideas.result(self.store, "middle", "fork", False)
        ideas.result(self.store, "opening", "centre", False)
        self.store.run("UPDATE drills SET due='2020-01-01'")
        o = Practice(self.store).overview()
        self.assertEqual(o["learned"], 2)
        self.assertEqual(openings.due(self.store), [])  # lessons are not opening lines
        self.assertEqual([x["id"] for x in ideas.overview(self.store, "middle") if x["tries"]], ["fork"])
        self.assertEqual(endgames.due(self.store), 0)

    def test_unknown_names(self):
        for part, name in (("middle", "nope"), ("red", "fork")):
            self.assertRaises(ValueError, ideas.lesson, self.store, part, name)
        for kind, theme in (("angle", "nope"), ("part", "Nope")):
            self.assertRaises(ValueError, Practice(self.store).session, kind, theme)
        self.assertEqual(Practice(self.store).session("part", "Middlegame"), [])

    def test_names_of_themes(self):
        self.assertEqual((named("mix"), named("kingsideAttack"), named("mateIn1")), ("Mixed", "Kingside attack", "Mate in 1"))
        self.assertIn("fork", BROWSE)

    def test_new_drills_show_their_idea(self):
        for t in endgames.TOPICS:
            self.assertTrue(chess.Board(t["fen"]).is_valid(), t["id"])
            if "fit" in t:
                self.assertTrue(t["fit"](chess.Board(t["fen"])), t["id"])


if __name__ == "__main__":
    unittest.main()
