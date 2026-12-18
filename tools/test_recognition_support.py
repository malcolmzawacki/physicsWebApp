"""Force-recognition planning and reading regressions for the practice and print paths."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import unittest

from docx import Document
from streamlit.testing.v1 import AppTest

from utils.recognition_support import organizer_groups, prepare_section
from utils.recognizing_forces import SCENARIO_BY_ID
from xtrct_docs.dynamics_activity_adapter import WorksheetRecognizingForces
from xtrct_docs.document_creator import create_doc


ROOT = Path(__file__).resolve().parents[1]


class RecognitionSupportTests(unittest.TestCase):
    def test_all_cases_keep_the_target_choices_and_grading(self):
        generator = WorksheetRecognizingForces()
        originals = [generator.choose_problem_dict("All contexts", "Standard") for _ in SCENARIO_BY_ID]
        self.assertEqual({p["worksheet_case"]["case_id"] for p in originals}, set(SCENARIO_BY_ID))
        section = {"problems": deepcopy(originals), "heading": "Recognizing Forces", "gap": 0,
                   "section_instructions": "Which forces act on each target? Select all that apply or write “none.”",
                   "organizing_help": True}
        prepare_section(section, "All contexts")
        for old, new in zip(originals, section["problems"]):
            with self.subTest(case=new["worksheet_case"]["case_id"]):
                self.assertEqual(old, {key: new[key] for key in old})
                self.assertEqual(new["worksheet_organizer"], organizer_groups())
                scenario = SCENARIO_BY_ID[new["worksheet_case"]["case_id"]]
                self.assertTrue(new["simple_question"].endswith(f"Target: {scenario.target}."))

        output = BytesIO()
        create_doc("Forces", lambda: [section], 1, output_path=output, open_document=False,
                   simple_text=True, bold_info=True, include_answer_key=False)
        document = Document(output)
        texts = [p.text for p in document.paragraphs]
        self.assertIn(section["simple_instructions"], texts)
        for question in document.tables:
            grids = question.cell(0, 0).tables
            self.assertEqual(len(grids), 2)
            self.assertTrue(all(not cell.text for cell in grids[1].rows[-1].cells))

    def test_practice_notes_do_not_submit_force_answers(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=25)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Recognizing Forces"
        app.run()
        self.assertFalse(app.exception)
        question_id = app.session_state.recognizing_forces_question_id
        key = f"recognizing_forces_plan_{question_id}_0_0"
        app.text_input(key=key).set_value("my notes").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.recognizing_forces_attempt["checks"], [])
        self.assertFalse(app.session_state.recognizing_forces_attempt["hint_used"])
        self.assertEqual(app.session_state.recognizing_forces_question_id, question_id)


if __name__ == "__main__":
    unittest.main()
