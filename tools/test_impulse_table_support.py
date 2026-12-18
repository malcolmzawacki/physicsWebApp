"""Check that practice and paper use the same plan for each impulse table."""

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.impulse_table_support import organizer_groups, prepare_section
from utils.momentum_bookkeeping import IMPULSE_TABLE_TARGETS, impulse_table
from xtrct_docs.momentum_activity_adapter import WorksheetImpulseTable
from xtrct_docs.payload_adapter import DocumentGenerator
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class ImpulseTableSupportTests(unittest.TestCase):
    def test_adjacent_plan_preserves_each_generated_table_and_answer(self):
        generator = WorksheetImpulseTable()
        for targets in IMPULSE_TABLE_TARGETS:
            with self.subTest(targets=targets):
                board = impulse_table(2, 3, -2, Fraction(1, 2), targets)
                build = DocumentGenerator(generator).section("Quiz", generator.topic, "Standard", count=1)
                with patch.object(generator, "make_board", return_value=board):
                    section, = build()
                problem, = section["problems"]
                section["section_instructions"] = problem.pop("section_instructions")
                original_table = deepcopy(problem["worksheet_table"])

                prepare_section(section, generator.topic)

                groups = organizer_groups(board.givens)
                self.assertEqual(problem["worksheet_organizer"], groups)
                self.assertEqual(problem["worksheet_table"], original_table)
                self.assertEqual(problem["answers"], [question.answer for question in board.questions])
                cells = dict(problem["worksheet_table"][1:])
                self.assertEqual(cells["Initial velocity (m/s)"], "3")
                self.assertTrue(any(value.startswith("-") for value in cells.values()))
                self.assertEqual({label for label, value in cells.items() if value == "________"}, set(targets))
                (_, fields), = groups
                self.assertEqual(len(fields), 2)
                self.assertTrue(set(fields).isdisjoint(cells))
                if "Duration (s)" in targets:
                    self.assertIn("Duration calculation (s)", fields)
                elif "Final velocity (m/s)" in targets:
                    self.assertIn("Signed velocity change (m/s)", fields)
                    self.assertIn("Final velocity calculation (m/s)", fields)
                else:
                    self.assertIn("Signed velocity change (m/s)", fields)
                    self.assertIn("Average force calculation (N)", fields)

                self.assertEqual(section["section_instructions"], generator.instructions)
                pattern = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                self.assertEqual(pattern.findall(section["section_instructions"]), ["durations in seconds", "Right is positive"])
                self.assertEqual(pattern.findall(section["simple_instructions"]), ["seconds for time", "Right is positive"])


if __name__ == "__main__":
    unittest.main()
