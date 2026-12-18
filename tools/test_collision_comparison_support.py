"""Check blank comparison plans and the accompanying worksheet directions."""

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.collision_comparison_support import organizer_groups, prepare_section
from utils.momentum_practice import collision_board
from xtrct_docs.momentum_activity_adapter import WorksheetCollisionComparisons
from xtrct_docs.payload_adapter import DocumentGenerator
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class CollisionComparisonSupportTests(unittest.TestCase):
    def test_shared_plan_preserves_known_and_unknown_duration_cases(self):
        generator = WorksheetCollisionComparisons()
        build = DocumentGenerator(generator).section("Quiz", generator.topic, "Standard", count=1)
        for duration in (Fraction(1, 2), None):
            with self.subTest(duration=duration):
                board = collision_board((2, 3, -2, duration), (6, -2, 0, Fraction(1, 4)))
                with patch.object(generator, "make_board", return_value=board):
                    section, = build()
                problem, = section["problems"]
                section["section_instructions"] = problem.pop("section_instructions")
                original_problem = deepcopy({
                    field: problem[field]
                    for field in ("question", "simple_question", "board_givens", "worksheet_parts", "answers", "units")
                })

                prepare_section(section, generator.topic)

                self.assertEqual({field: problem[field] for field in original_problem}, original_problem)
                self.assertEqual(problem["worksheet_organizer"], organizer_groups(board.givens))
                self.assertEqual(problem["worksheet_organizer"], [
                    (f"Case {letter}", [
                        "Signed velocity change (m/s)",
                        "Momentum change magnitude (kg·m/s)",
                        "Average net force reasoning",
                    ])
                    for letter in "AB"
                ])
                self.assertEqual(problem["answers"], [question.answer for question in board.questions])
                self.assertEqual([part["choices"] for part in problem["worksheet_parts"]],
                                 [list(question.choices) for question in board.questions])
                self.assertFalse(problem["auto_emphasis"])
                self.assertIn("**Case A**", problem["simple_question"])
                self.assertIn("-2 m/s", problem["simple_question"])
                self.assertEqual("Duration unknown" in problem["simple_question"], duration is None)

                self.assertEqual(section["section_instructions"], generator.instructions)
                cues = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                for field in ("section_instructions", "simple_instructions"):
                    self.assertEqual(cues.findall(section[field]), ["separate collisions", "Right is positive"])
                    self.assertIn("Circle one answer per part.", section[field])


if __name__ == "__main__":
    unittest.main()
