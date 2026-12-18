"""Check practice notes and worksheet reading support for Force and Motion Matching."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import unittest

from docx import Document
from streamlit.testing.v1 import AppTest

from utils.force_motion_match import CASE_BY_ID, MOTION_DISPLAYS
from utils.motion_match_support import organizer_groups, prepare_section
from utils.worksheet_ui import generate_sections, render_document
from xtrct_docs.dynamics_activity_adapter import WorksheetForceMotion
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class MotionMatchSupportTests(unittest.TestCase):
    def test_all_cases_keep_their_sampled_questions_options_and_answers(self):
        generator = WorksheetForceMotion()
        for display in MOTION_DISPLAYS:
            with self.subTest(display=display):
                kind = f"All situations / {display}"
                problems = [generator.choose_problem_dict(kind, "Standard") for _ in CASE_BY_ID]
                original = deepcopy(problems)
                section = {"problems": problems}
                prepare_section(section, kind)
                self.assertEqual({p["worksheet_case"]["case_id"] for p in problems}, set(CASE_BY_ID))
                for problem, before in zip(problems, original, strict=True):
                    self.assertEqual({key: problem[key] for key in before}, before)
                    self.assertEqual(problem["worksheet_organizer"], organizer_groups(display))
                    self.assertLess(len(problem["simple_question"]), len(problem["question"]))
                    emphasis = emphasis_pattern(tuple(problem["emphasis_terms"]), False)
                    self.assertTrue(emphasis.search(problem["question"]))
                    self.assertTrue(emphasis.search(problem["simple_question"]))
                for instructions in (section["section_instructions"], section["simple_instructions"]):
                    self.assertIn("same axis", instructions)
                    self.assertIn("velocity is unknown", instructions)
                    self.assertIn("forces stay", instructions)
                    if display == "Dot diagrams":
                        self.assertIn("equal", instructions)
                        self.assertIn("gaps", instructions)
                    elif display != "Written descriptions":
                        self.assertIn("Right and up are positive", instructions)
                        self.assertIn("0 to 3", instructions)
                        if display == "Mixed graph types":
                            self.assertIn("vertical axis", instructions)

    def test_worksheet_export_uses_simple_directions_and_blank_graph_organizer(self):
        kind = "All situations / Mixed graph types"
        sections = generate_sections([("Force and Motion Matching", kind, "Standard", "mixed", 1)])
        problem = sections[0]["problems"][0]
        data = render_document(sections, "None", False, simple_text=True, bold_info=True,
                               section_layouts=[("None", False, False, True)])
        document = Document(BytesIO(data))
        self.assertEqual(len(document.inline_shapes), 1)
        self.assertIn(sections[0]["simple_instructions"], [p.text for p in document.paragraphs])
        question_cell = document.tables[0].cell(0, 0)
        self.assertTrue(any(problem["simple_question"] in p.text for p in question_cell.paragraphs))
        organizer = question_cell.tables[-1]
        self.assertEqual([cell.text for cell in organizer.rows[0].cells], organizer_groups(MOTION_DISPLAYS[-1])[0][1])
        self.assertTrue(all(not cell.text for cell in organizer.rows[1].cells))

    def test_practice_notes_reset_without_submitting(self):
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Force and Motion Matching"
        app.run()
        self.assertFalse(app.exception)
        prefix = "force_motion_match"
        qid = app.session_state[f"{prefix}_question_id"]
        key = f"{prefix}_plan_{qid}_0_1"
        app.selectbox(key=f"{prefix}_display").select("Dot diagrams").run()
        self.assertEqual(app.text_input(key=key).label, "Dot order and gap changes")
        app.text_input(key=key).set_value("My notes").run()
        self.assertEqual(app.text_input(key=key).value, "My notes")
        self.assertEqual(app.session_state[f"{prefix}_question_id"], qid)
        self.assertFalse(app.session_state[f"{prefix}_attempt"]["checks"])
        app.button(key=f"{prefix}_next_{qid}").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input(key=f"{prefix}_plan_{qid + 1}_0_1").value, "")


if __name__ == "__main__":
    unittest.main()
