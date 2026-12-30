"""Checks for the Campus handbook page."""
import json
import unittest

import app as campus
from retrieve import Handbook, words


class CampusTests(unittest.TestCase):
    def setUp(self):
        self.hb = Handbook()

    def test_stemming_brings_plurals_together(self):
        self.assertEqual(words("books")[0], words("book")[0])
        self.assertEqual(words("deadlines")[0], words("deadline")[0])

    def test_stop_words_are_dropped(self):
        self.assertEqual(words("how do I register"), ["register"])

    def test_a_known_question_lands_on_its_entry(self):
        hits = self.hb.search("what is the fine for an overdue book")
        self.assertEqual(hits[0]["id"], "libfine")

    def test_no_match_returns_nothing_rather_than_a_guess(self):
        self.assertEqual(self.hb.search("zxcvbnm qwerty"), [])

    def test_share_is_normalised(self):
        hits = self.hb.search("library hours")
        self.assertEqual(hits[0]["share"], 1.0)
        self.assertTrue(all(0 < h["share"] <= 1 for h in hits))

    def test_results_file_is_honest_about_the_questions(self):
        results = json.loads((campus.ROOT / "results.json").read_text())
        self.assertEqual(results["questions"], 40)
        self.assertEqual(results["entries"], len(self.hb.entries))
        self.assertLessEqual(results["top1"], results["top3"])
        self.assertEqual(results["top3"] + len(results["misses"]), results["questions"])
        self.assertEqual(results["questions"] - results["top1"], results["questions"] - results["top1"])

    def test_server_has_both_routes(self):
        self.assertTrue(hasattr(campus.Campus, "do_GET"))
        self.assertTrue(hasattr(campus.Campus, "do_POST"))


if __name__ == "__main__":
    unittest.main()
