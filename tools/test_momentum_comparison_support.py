"""Check blank planning fields and both reading modes for the cart comparisons."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.momentum_comparison_support import organizer_groups, prepare_section
from utils.momentum_practice import DOUBLE_MASS, DOUBLE_MASS_AT_REST, HALF_SPEED, momentum_board
from xtrct_docs.momentum_activity_adapter import WorksheetMomentumComparisons
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class MomentumComparisonSupportTests(unittest.TestCase):
    def test_blank_plan_preserves_signed_cases_ties_and_choice_order(self):
        adapter = WorksheetMomentumComparisons()
        cases = (
            (((2, -3), (3, 2), (1, 4)), HALF_SPEED, ["1", "1", "2", "Left", "Halves"]),
            (((3, 1), (2, -5), (4, 2)), DOUBLE_MASS, ["3", "1", "2", "Right", "Doubles"]),
            (((1, 0), (2, 0), (3, -4)), DOUBLE_MASS_AT_REST,
             ["2", "2", "1", "No direction", "Stays the same"]),
        )
        for carts, change, answers in cases:
            with self.subTest(carts=carts):
                board = momentum_board(carts, change)
                with patch.object(adapter, "make_board", return_value=board):
                    problem = adapter.choose_problem_dict(adapter.topic, "Standard")
                instructions = problem.pop("section_instructions")
                original = deepcopy(problem)
                section = {"section_instructions": instructions, "problems": [problem]}

                prepare_section(section, adapter.topic)

                self.assertEqual(section["section_instructions"], instructions)
                self.assertEqual({key: problem[key] for key in original}, original)
                self.assertEqual(problem["answers"], answers)
                self.assertEqual([part["choices"] for part in problem["worksheet_parts"]],
                                 [list(question.choices) for question in board.questions])
                expected = [("Signed momentum (kg·m/s)", ["Cart A", "Cart B", "Cart C"])]
                self.assertEqual(problem["worksheet_organizer"], expected)
                self.assertEqual(organizer_groups(board.givens), expected)
                self.assertFalse(problem["auto_emphasis"])
                for letter, (_, velocity) in zip("ABC", carts, strict=True):
                    self.assertIn(f"**Cart {letter}**", problem["question"])
                    self.assertIn(f"**Cart {letter}**", problem["simple_question"])
                    self.assertIn(f"{velocity} m/s", problem["simple_question"])

                simple = section["simple_instructions"]
                self.assertIn("greatest (1)", simple)
                self.assertIn("Use the next rank after a tie", simple)
                self.assertIn("Circle one choice per part", simple)
                cues = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                self.assertEqual(cues.findall(instructions),
                                 ["momentum magnitudes", "same rank", "Right is positive"])
                self.assertEqual(cues.findall(simple),
                                 ["momentum magnitudes", "Ties share a rank", "Right is positive"])


if __name__ == "__main__":
    unittest.main()
