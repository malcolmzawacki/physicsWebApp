"""Check signed givens, reading cues and blank plans for numerical collisions."""
from io import BytesIO
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

from docx import Document
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.collisions_support import organizer_groups
from utils.generators.momentum_generators.collision_generator import CollisionGenerator
from utils.worksheet_ui import generate_sections, render_document
from xtrct_docs.print_organizer import organizer_kind
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class CollisionsSupportTests(unittest.TestCase):
    @patch("utils.generators.momentum_generators.collision_generator.random.sample",
           return_value=["tuba", "golf ball"])
    @patch.object(CollisionGenerator, "numbers")
    def test_both_reading_modes_keep_each_collision_and_its_signed_givens(self, mock_numbers, _):
        cases = (
            ((2, 4, 1, -2, 0, 6, 2), "head-on"),
            ((1, 0, 1, -4, -4, 0, -2), "stationary"),
            ((3, -8, 2, -3, -4, -9, -6), "catches up to"),
        )
        for kind in CollisionGenerator().get_problem_types():
            elastic = kind == "Elastic Collision"
            for numbers, event in cases:
                with self.subTest(kind=kind, event=event):
                    mock_numbers.return_value = numbers
                    section, = generate_sections([("Collisions", kind, "Easy", "mixed", 1)])
                    problem, = section["problems"]
                    m1, v1, m2, v2, v1_final, v2_final, shared_final = numbers
                    expected = [f"{m1} kg", f"{v1} m/s", f"{m2} kg", f"{v2} m/s"]
                    if elastic:
                        expected.append(f"{v1_final} m/s")
                    pattern = emphasis_pattern(tuple(problem["emphasis_terms"]))
                    for stem in (problem["question"], problem["simple_question"]):
                        self.assertLess(stem.index("tuba"), stem.index("golf ball"))
                        self.assertEqual(re.findall(r"-?\d+ (?:kg|m/s)", stem), expected)
                        self.assertIn(event, pattern.findall(stem))
                        self.assertNotIn("Take right as positive", stem)
                    task = "second object's final velocity" if elastic else "shared final velocity"
                    self.assertIn(task, section["section_instructions"])
                    self.assertIn("Take right as positive", section["section_instructions"])
                    self.assertEqual(problem["answers"], [v2_final if elastic else shared_final])
                    target = "golf ball final velocity" if elastic else "tuba and golf ball combined final velocity"
                    self.assertEqual(problem["units"], [f"{target} (m/s)"])

    def test_export_writes_only_blank_planning_fields_for_each_type(self):
        for kind, final_label in (
            ("Elastic Collision", "Object 2 final velocity (m/s)"),
            ("Inelastic Collision", "Shared final velocity (m/s)"),
        ):
            with self.subTest(kind=kind):
                sections = generate_sections([("Collisions", kind, "Easy", "mixed", 1)])
                problem, = sections[0]["problems"]
                groups = organizer_groups(problem)
                self.assertEqual(organizer_kind(problem), "worksheet_organizer")
                self.assertEqual(problem["worksheet_organizer"], groups)
                self.assertEqual(groups[-1][1][-1], final_label)
                document = Document(BytesIO(render_document(
                    sections, "None", False, simple_text=True, bold_info=True,
                    section_layouts=[("None", False, False, True)],
                )))
                tables = document.tables[0].cell(0, 0).tables
                for table, (_, labels) in zip(tables, groups, strict=True):
                    self.assertEqual([cell.text for cell in table.rows[0].cells], labels)
                    self.assertTrue(all(not cell.text for cell in table.rows[1].cells))

    def test_practice_plan_clears_on_next_question_without_checking_answers(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Momentum"
        app.session_state.router_activity = "Collisions"
        app.run()
        self.assertFalse(app.exception)
        qid = app.session_state["collisions_question_id"]
        key = f"collisions_plan_{qid}_0_1"
        self.assertEqual(app.text_input(key=key).label, "Initial velocity (m/s)")
        app.text_input(key=key).set_value("-2").run()
        self.assertEqual(app.text_input(key=key).value, "-2")
        self.assertFalse(app.session_state.filtered_state.get("practice_answer_history"))
        app.button(key="collisions_new_question").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input(key=f"collisions_plan_{qid + 1}_0_1").value, "")


if __name__ == "__main__":
    unittest.main()
