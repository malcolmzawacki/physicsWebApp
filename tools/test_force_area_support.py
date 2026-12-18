"""Check the force-time graph organizer and reading directions."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from matplotlib.backends.backend_agg import FigureCanvasAgg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.force_area_support import organizer_groups, prepare_section
from utils.momentum_bookkeeping import force_area
from xtrct_docs.momentum_activity_adapter import WorksheetForceTimeGraphs
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class ForceAreaSupportTests(unittest.TestCase):
    def test_print_graph_keeps_force_labels_legible_around_zero(self):
        adapter = WorksheetForceTimeGraphs()
        for positive, negative in ((10, -1), (1, -10), (9, -1), (1, -9), (10, -2), (2, -10)):
            with self.subTest(positive=positive, negative=negative):
                profile = ((0, positive), (2, positive), (2, negative), (3, negative))
                figure = adapter.generate_diagram(profile)
                figure.set_dpi(200)
                canvas = FigureCanvasAgg(figure)
                canvas.draw()
                axis = figure.axes[0]
                self.assertEqual(list(axis.get_yticks()), [negative, 0, positive])
                self.assertEqual(list(axis.lines[0].get_ydata()), [0, 0])
                boxes = [label.get_window_extent(canvas.get_renderer()) for label in axis.get_yticklabels()]
                minimum_gap = figure.dpi / 72
                for lower, upper in zip(boxes, boxes[1:]):
                    self.assertGreaterEqual(upper.y0 - lower.y1, minimum_gap)

    def test_support_preserves_graphs_answers_and_prompts_at_each_level(self):
        cases = (
            ("Easy", ((0, 3), (2, 3)), 6, "Right"),
            ("Easy", ((0, -3), (2, -3)), -6, "Left"),
            ("Medium", ((0, 0), (1, 4), (3, 0)), 6, "Right"),
            ("Medium", ((0, 2), (3, 2), (3, -3), (5, -3)), 0, "No change"),
            ("Hard", ((0, 0), (1, -4), (2, -4), (4, 0)), -10, "Left"),
            ("Hard", ((0, 0), (1, 4), (2, 4), (3, 0), (4, -2), (5, 0)), 6, "Right"),
        )
        adapter = WorksheetForceTimeGraphs()
        for difficulty, profile, impulse, direction in cases:
            with self.subTest(difficulty=difficulty, profile=profile):
                board = force_area(profile)
                with patch.object(adapter, "make_board", return_value=board):
                    problem = adapter.choose_problem_dict(adapter.topic, difficulty)
                instructions = problem.pop("section_instructions")
                original = deepcopy(problem)
                section = {"section_instructions": instructions, "problems": [problem]}

                prepare_section(section, adapter.topic)

                self.assertEqual(section["section_instructions"], instructions)
                self.assertEqual({key: problem[key] for key in original}, original)
                self.assertEqual(problem["diagram_data"], profile)
                self.assertEqual(problem["answers"], [impulse, direction])
                self.assertEqual(problem["worksheet_parts"][1]["choices"], ["Right", "Left", "No change"])
                self.assertEqual(problem["worksheet_organizer"], organizer_groups(board.givens))
                self.assertEqual(problem["worksheet_organizer"], [
                    ("Signed areas", ["Above the time axis (N·s)", "Below the time axis (N·s)"]),
                    ("Combine the areas", ["Net impulse calculation", "Reason for momentum change direction"]),
                ])
                cues = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                for wording in (instructions, section["simple_instructions"]):
                    self.assertCountEqual([match.lower() for match in cues.findall(wording)],
                                          section["emphasis_terms"])


if __name__ == "__main__":
    unittest.main()
