# test_yahtzee.py
import unittest
from hand import Hand
from scoreboard import ScoreBoard


class TestYahtzee(unittest.TestCase):
    def test_hand(self):
        h = Hand()
        h.roll()
        values = h.get_values()
        self.assertTrue(all(1 <= v <= 6 for v in values))

    def test_score_ones(self):
        b = ScoreBoard()
        self.assertEqual(b.calculate("1or", [1, 1, 3, 4, 5]), 2)


if __name__ == "__main__":
    unittest.main()
