"""Check incline planning and reading options for all six sampled variants."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.generators.forces.incline_generator import InclineGenerator
from utils.incline_support import organizer_groups, prepare_section
from utils.problem_payload import payload_from_dict
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class InclineSupportTests(unittest.TestCase):
    @patch("utils.generators.forces.incline_generator.random_noun", return_value="record player")
    def test_kinetic_questions_state_sliding_direction_and_keep_the_object_name(self, _):
        generator = InclineGenerator()
        for target in ("accel", "coeff"):
            with self.subTest(target=target):
                problem = generator.kinetic_friction_incline(solve_for=target)
                self.assertIn("record player slides downhill", problem["question"])
                prepare_section({"problems": [problem]}, "Kinetic Friction Incline")
                self.assertIn("record player slides downhill", problem["simple_question"])
                if target == "accel":
                    self.assertIn("record player's acceleration", problem["units"][0])

    def test_alternate_stems_use_the_displayed_givens_and_keep_the_same_target(self):
        generator = InclineGenerator()
        for kind, generate, targets in (
            ("Static Incline", generator.static_incline, ("angle", "static coeff")),
            ("Frictionless Incline", generator.frictionless_incline, ("angle", "accel")),
            ("Kinetic Friction Incline", generator.kinetic_friction_incline, ("accel", "coeff")),
        ):
            for target in targets:
                with self.subTest(kind=kind, target=target):
                    problem = generate(solve_for=target)
                    before = payload_from_dict(problem)
                    section = {"section_instructions": "Use g = 10 m/s².", "problems": [problem]}
                    prepare_section(section, kind)
                    after = payload_from_dict(problem)
                    incline = before.extras["incline"]
                    for label, value in incline["given"].items():
                        self.assertIn(f"{label} = {value}", after.extras["simple_question"])
                        self.assertIn(value.replace("°", " degrees"), before.question)
                    self.assertIn(incline["target"], after.extras["simple_question"])
                    self.assertEqual(after.answers, before.answers)
                    self.assertEqual(after.units, before.units)
                    self.assertEqual(after.question, before.question)
                    self.assertEqual(section["section_instructions"], "Use g = 10 m/s².")
                    groups = organizer_groups({**before.extras, "problem_type": kind})
                    self.assertEqual(after.extras["worksheet_organizer"], groups)
                    for caption, labels in groups:
                        self.assertTrue(caption and labels)
                        for value in incline["given"].values():
                            self.assertFalse(any(value in label for label in labels))
                    pattern = emphasis_pattern(tuple(after.extras["emphasis_terms"]))
                    for label, value in incline["given"].items():
                        if label.startswith("Coefficient"):
                            self.assertIn(value, pattern.findall(after.extras["simple_question"]))

    def test_old_questions_without_planning_metadata_still_render(self):
        self.assertEqual(organizer_groups({"problem_type": "Static Incline"}), [])


if __name__ == "__main__":
    unittest.main()
