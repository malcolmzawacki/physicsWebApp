"""Check both reading modes and the blank plan for the sticking collision ledger."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.ledger_support import organizer_groups, prepare_section
from utils.momentum_bookkeeping import sticking_ledger
from xtrct_docs.momentum_activity_adapter import WorksheetStickingLedger
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class LedgerSupportTests(unittest.TestCase):
    def test_worksheet_keeps_signed_cart_data_and_the_original_ledger(self):
        adapter = WorksheetStickingLedger()
        for values in ((2, 3, 3, -2), (2, 3, 1, 0), (2, -1, 1, -4)):
            with self.subTest(values=values):
                board = sticking_ledger(*values)
                with patch.object(adapter, "make_board", return_value=board):
                    problem = adapter.choose_problem_dict(adapter.topic, "Standard")
                instructions = problem.pop("section_instructions")
                original = deepcopy(problem)
                section = {"section_instructions": instructions, "problems": [problem]}

                prepare_section(section, adapter.topic)

                self.assertEqual(section["section_instructions"], instructions)
                self.assertEqual({key: problem[key] for key in original}, original)
                self.assertEqual(problem["board_givens"], board.givens)
                self.assertEqual(problem["answers"], [question.answer for question in board.questions])
                self.assertEqual([row[0] for row in problem["worksheet_table"]],
                                 ["Object", "Cart A", "Cart B", "Both carts"])
                self.assertEqual(sum(row.count("________") for row in problem["worksheet_table"]), 6)
                self.assertEqual(problem["worksheet_organizer"], organizer_groups(board.givens))
                self.assertEqual(problem["worksheet_organizer"], [
                    ("Before the collision", ["Cart A momentum calculation", "Cart B momentum calculation"]),
                    ("After the carts stick", ["Combined mass (kg)", "Shared velocity calculation"]),
                ])

                cues = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                self.assertEqual(cues.findall(instructions),
                                 ["collide and stick", "External horizontal impulse", "right as positive"])
                self.assertEqual(cues.findall(section["simple_instructions"]),
                                 ["collide and stick", "external horizontal impulse", "Right is positive"])


if __name__ == "__main__":
    unittest.main()
