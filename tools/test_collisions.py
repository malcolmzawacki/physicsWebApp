"""Bounded integer collision generation and signed answer checks."""
import random
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.generators.momentum_generators.collision_generator import CollisionGenerator
from utils.grading import answer_matches
from utils.problem_payload import payload_from_dict


class CollisionTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(random.setstate, random.getstate())
        random.seed(451)
        self.generator = CollisionGenerator()

    def test_integer_collisions(self):
        with self.assertRaises(ValueError):
            self.generator.numbers(2)
        for bound in (3, 10, 20, 50):
            counts = Counter()
            for _ in range(10000):
                values = self.generator.numbers(bound)
                m, u, n, v, x, y, c = values
                self.assertTrue(all(type(i) is int for i in values))
                self.assertTrue(1 <= m <= bound and 1 <= n <= bound)
                self.assertLessEqual(max(map(abs, (u, v, x, y, c))), bound)
                self.assertEqual(m*u + n*v, m*x + n*y)
                self.assertEqual(m*u*u + n*v*v, m*x*x + n*y*y)
                self.assertEqual(m*u + n*v, (m + n)*c)
                self.assertEqual(u-v, y-x)
                self.assertNotEqual(u, v)

                if c == 0:
                    kind = "balanced"
                elif u*v == 0:
                    kind = "stationary"
                elif u*v < 0:
                    kind = "head-on"
                else:
                    kind = "overtaking"
                counts[kind] += 1
                counts["right"] += c > 0
                counts["first approaches from left"] += u > v

            for kind in self.generator.SCENARIO_WEIGHTS:
                self.assertAlmostEqual(counts[kind], 2500, delta=200)
            self.assertAlmostEqual(counts["right"], 3750, delta=250)
            self.assertAlmostEqual(counts["first approaches from left"], 5000, delta=250)

    def test_signed_prompts(self):
        for difficulty in ("Easy", "Medium", "Hard"):
            for kind in self.generator.stored_metadata():
                signs = set()
                for _ in range(500):
                    payload = payload_from_dict(self.generator.choose_problem_dict(kind, difficulty))
                    question = payload.question
                    m, u, n, v, *after = map(int, re.findall(r"(-?\d+) (?:kg|m/s)", question))
                    self.assertEqual("head-on" in question, u*v < 0)
                    self.assertEqual("stationary" in question, u*v == 0)
                    self.assertEqual("catches up" in question, u*v > 0)
                    momentum = m*u + n*v
                    if kind == "Elastic Collision":
                        x, = after
                        expected = (momentum - m*x) / n
                    else:
                        expected = momentum / (m + n)
                    answer, = payload.answers
                    self.assertEqual(answer, expected)
                    self.assertTrue(answer_matches(str(expected), answer))
                    self.assertFalse(answer_matches(str(-expected or 1), answer))
                    signs.add((answer > 0) - (answer < 0))
                self.assertEqual(signs, {-1, 0, 1})


if __name__ == "__main__":
    unittest.main()
