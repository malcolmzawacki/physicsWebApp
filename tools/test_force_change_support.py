"""Check Change of State planning notes and worksheet reading support."""
from copy import deepcopy
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from utils.force_change import CASES, CASE_BY_ID
from utils.force_change_support import organizer_groups
from xtrct_docs.dynamics_activity_adapter import WorksheetForceChange
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class ForceChangeSupportTests(unittest.TestCase):
    def test_worksheet_keeps_each_case_diagram_choice_and_answer(self):
        kind = "All situations"
        generator = WorksheetForceChange()
        problems = [generator.choose_problem_dict(kind, "Standard") for _ in CASES]
        originals = deepcopy(problems)
        section = {"problems": problems}
        prepare_mechanics_section(section, "Change of State", kind)

        self.assertLess(len(section["simple_instructions"]), len(section["section_instructions"]))
        self.assertIn("exactly one interaction", section["simple_instructions"])
        self.assertEqual({p["worksheet_case"]["case_id"] for p in problems}, set(CASE_BY_ID))
        for before, problem in zip(originals, problems, strict=True):
            self.assertEqual({key: problem[key] for key in before}, before)
            self.assertEqual(problem["worksheet_organizer"], organizer_groups())
            cues = emphasis_pattern(tuple(problem["emphasis_terms"]), automatic=False)
            case = CASE_BY_ID[problem["worksheet_case"]["case_id"]]
            self.assertTrue(cues.search(case.request), case.id)

    def test_practice_notes_clear_when_skipping_and_do_not_change_selection(self):
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Change of State"
        app.run()
        self.assertFalse(app.exception)
        prefix = "force_change"
        question_id = app.session_state[f"{prefix}_question_id"]
        app.session_state[f"{prefix}_cards_{question_id}"] = {"question_id": question_id, "indices": [0]}
        app.run()
        attempt = deepcopy(app.session_state[f"{prefix}_attempt"])
        self.assertEqual(attempt["selection"], (0,))
        key = f"{prefix}_plan_{question_id}_0_0"
        app.text_input(key=key).set_value("My plan").run()
        self.assertEqual(app.text_input(key=key).value, "My plan")
        self.assertEqual(app.session_state[f"{prefix}_attempt"], attempt)
        app.button(key=f"{prefix}_next_{question_id}").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input(key=f"{prefix}_plan_{question_id + 1}_0_0").value, "")


if __name__ == "__main__":
    unittest.main()
