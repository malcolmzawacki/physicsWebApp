"""Check worksheet and practice supports for free-body diagram matching."""
from copy import deepcopy
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from utils.diagram_match_support import organizer_groups, prepare_section
from utils.force_diagram_match import CASES, CASE_BY_ID
from xtrct_docs.dynamics_activity_adapter import WorksheetForceDiagramMatch
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class DiagramMatchSupportTests(unittest.TestCase):
    def test_reading_support_preserves_all_cases_and_option_orders(self):
        kind = "All contexts"
        generator = WorksheetForceDiagramMatch()
        problems = [generator.choose_problem_dict(kind, "Standard") for _ in CASES]
        originals = deepcopy(problems)
        section = {"problems": problems}
        prepare_mechanics_section(section, "Match the Free-Body Diagram", kind)
        prepare_section(section, kind)
        self.assertLess(len(section["simple_instructions"]), len(section["section_instructions"]))
        self.assertIn("same axis", section["simple_instructions"])
        self.assertEqual({p["worksheet_case"]["case_id"] for p in problems}, set(CASE_BY_ID))
        for before, problem in zip(originals, problems, strict=True):
            case = CASE_BY_ID[problem["worksheet_case"]["case_id"]]
            self.assertEqual({key: problem[key] for key in before}, before)
            self.assertEqual(problem["worksheet_organizer"], organizer_groups())
            emphasis = emphasis_pattern(tuple(problem["emphasis_terms"]))
            self.assertIn(f"Target: {case.scenario.target}", emphasis.findall(problem["question"]))

    def test_practice_notes_reset_without_submitting(self):
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Match the Free-Body Diagram"
        app.run()
        self.assertFalse(app.exception)
        prefix = "force_diagram_match"
        question_id = app.session_state[f"{prefix}_question_id"]
        key = f"{prefix}_plan_{question_id}_0_0"
        app.text_input(key=key).set_value("My plan").run()
        self.assertEqual(app.text_input(key=key).value, "My plan")
        self.assertEqual(app.session_state[f"{prefix}_question_id"], question_id)
        self.assertFalse(app.session_state[f"{prefix}_attempt"]["checks"])
        next(button for button in app.button if button.label == "Skip question").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input(key=f"{prefix}_plan_{question_id + 1}_0_0").value, "")


if __name__ == "__main__":
    unittest.main()
