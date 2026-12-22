"""Tests for the scorer: a correct text passes every check and each kind of mistake is caught.

Usage: python benchmark/test_score.py
"""
import unittest

from make_prompts import AREAS, GLOBAL, TOPICS, area_rules, topic_rules
from score import checks


def ideal(want):
    b = want["bullet"]
    return (f"{want['first']}\n\nCome to Café Example on {want['date']} at {want['time']} for {want['price']}\n"
            f"{b} one\n{b} two\n{b} three\n{want['phrase']}.\n{want['last']}")


class ScorerTest(unittest.TestCase):
    def setUp(self):
        self.want = {**GLOBAL, **area_rules(0)[0], **topic_rules(0, 1)[0]}
        self.good = ideal(self.want)

    def failed(self, text):
        return {name for name, ok in checks(text, self.want).items() if not ok}

    def test_correct_text_passes_for_every_topic(self):
        for i in range(len(AREAS)):
            for j in range(len(TOPICS)):
                want = {**GLOBAL, **area_rules(i)[0], **topic_rules(i, j)[0]}
                self.assertTrue(all(checks(ideal(want), want).values()), (AREAS[i], TOPICS[j]))

    def test_each_mistake_is_caught(self):
        w = self.want
        mistakes = {
            "no exclamation marks": self.good.replace(" one", " one!"),
            "café name once": self.good.replace(" two", " Café Example"),
            "date format": self.good.replace(w["date"], GLOBAL["date"]),
            "price format": self.good.replace(w["price"], GLOBAL["price"]),
            "time format": self.good.replace(w["time"], GLOBAL["time"]),
            "required sentence": self.good.replace(w["phrase"], "Hello"),
            "banned word": self.good.replace(" two", f" {w['banned']}"),
            "first line": "Hello\n" + self.good,
            "last line": self.good + "\nBye",
            "list marker": self.good.replace(f"{w['bullet']} one", "1. one"),
            "word limit": self.good.replace(" two", " word" * 100),
        }
        for check, text in mistakes.items():
            self.assertIn(check, self.failed(text))
        self.assertEqual(set(mistakes), set(checks(self.good, w)))


if __name__ == "__main__":
    unittest.main()
