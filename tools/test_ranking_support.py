"""Check ranking planning in the worksheet and routed practice activity."""
from copy import deepcopy
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from utils.force_ranking import COMPARISONS
from utils.ranking_support import organizer_groups
from xtrct_docs.dynamics_activity_adapter import WorksheetForceRanking
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class RankingSupportTests(unittest.TestCase):
    def test_worksheet_support_preserves_the_board_and_ranking(self):
        activity = "Net Force and Acceleration Ranking"
        generator = WorksheetForceRanking()
        for kind in generator.get_problem_types():
            with self.subTest(kind=kind):
                problem = generator.choose_problem_dict(kind, "Standard")
                original = deepcopy(problem)
                section = {"problems": [problem]}
                prepare_mechanics_section(section, activity, kind)
                quantity, comparison, _, _ = kind.split(" / ")
                instructions = section["simple_instructions"]
                self.assertLess(len(instructions), len(section["section_instructions"]))
                self.assertIn("greatest to least", instructions)
                self.assertIn("Use ‘=’ for ties", instructions)
                mode_rule = "Ignore signs" if comparison == COMPARISONS[0] else "Right is positive"
                emphasis = emphasis_pattern(tuple(section["emphasis_terms"]), automatic=False)
                self.assertIn(mode_rule, emphasis.findall(instructions))
                self.assertEqual({key: problem[key] for key in original}, original)
                self.assertEqual(problem["worksheet_organizer"], organizer_groups(quantity, comparison))
                self.assertEqual(problem["worksheet_organizer"][0][1], ["Cases A and B", "Cases C and D"])

    def test_practice_notes_clear_when_ranking_same_cases_by_other_quantity(self):
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Net Force and Acceleration Ranking"
        app.run()
        self.assertFalse(app.exception)
        question_id = app.session_state.force_ranking_question_id
        cases = app.session_state.force_ranking_attempt["cases"]
        key = f"force_ranking_plan_{question_id}_0_0"
        app.text_input(key=key).set_value("A is larger than B").run()
        self.assertEqual(app.text_input(key=key).value, "A is larger than B")
        self.assertEqual(app.session_state.force_ranking_question_id, question_id)
        self.assertFalse(app.session_state.force_ranking_attempt["checks"])
        next(button for button in app.button if button.label == "Rank the same cases by the other quantity").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.force_ranking_attempt["cases"], cases)
        self.assertEqual(app.text_input(key=f"force_ranking_plan_{question_id + 1}_0_0").value, "")


if __name__ == "__main__":
    unittest.main()
