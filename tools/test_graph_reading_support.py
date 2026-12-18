"""Verify graph-reading supports use graph observations and preserve the six cases."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.graph_reading_support import organizer_groups, prepare_section
from xtrct_docs.motion_graph_adapter import WorksheetMotionGraphs
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class GraphReadingSupportTests(unittest.TestCase):
    def test_practice_organizer_uses_the_graph_type_only(self):
        position = organizer_groups({"problem_type": "Position-Time Graph"})
        velocity = organizer_groups({"problem_type": "Velocity-Time Graph"})
        self.assertIn("Slope sign", position[0][1])
        self.assertIn("Velocity sign", velocity[0][1])
        self.assertTrue(all(len(fields) == 3 for _, fields in position + velocity))
        self.assertEqual(organizer_groups({}), [])

    def test_reading_options_preserve_choices_and_all_six_shapes(self):
        adapter = WorksheetMotionGraphs()
        for kind in adapter.get_problem_types():
            with self.subTest(kind=kind):
                problems = [adapter.choose_problem_dict(kind) for _ in range(6)]
                before = deepcopy(problems)
                section = {"problems": problems}
                prepare_section(section, kind)
                self.assertEqual(len({p["diagram_data"]["graph_type"] for p in problems}), 6)
                self.assertLess(len(section["simple_instructions"]), len(section["section_instructions"]))
                pattern = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                self.assertIn("direction of motion", pattern.findall(section["section_instructions"]))
                self.assertIn("motion state", pattern.findall(section["simple_instructions"]))
                for original, adapted in zip(before, problems):
                    self.assertTrue(adapted["suppress_question_text"])
                    self.assertEqual(adapted["worksheet_organizer"], organizer_groups({"problem_type": kind}))
                    self.assertEqual({key: adapted[key] for key in original}, original)


if __name__ == "__main__":
    unittest.main()
