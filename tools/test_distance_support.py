"""Check activity-specific Distance & Displacement support across the worksheet catalog."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.distance_support import organizer_groups, prepare_section
from utils.generators.kinematics.dist_disp_generator import DistDispGenerator
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class DistanceSupportTests(unittest.TestCase):
    def test_one_axis_includes_opposite_even_if_unused(self):
        problem = {"diagram_data": [("North", 32), ("North", 45)]}
        groups = organizer_groups(problem)
        self.assertEqual(groups, [("Group the legs by direction", [
            "Distance traveled north (m)",
            "Distance traveled south (m)",
        ])])

    def test_two_axes_have_signed_component_planning_fields(self):
        problem = {"diagram_data": [("East", 3), ("South", 20)]}
        groups = organizer_groups(problem)
        self.assertEqual(groups, [
            ("East–west axis (east is positive)", [
                "Distance traveled east (m)", "Distance traveled west (m)", "Signed displacement (m)",
            ]),
            ("North–south axis (north is positive)", [
                "Distance traveled north (m)", "Distance traveled south (m)", "Signed displacement (m)",
            ]),
        ])

    def test_planning_fields_do_not_require_legacy_questions_to_have_diagrams(self):
        self.assertEqual(organizer_groups({"question": "A legacy question."}), [])

    def test_both_wording_modes_retain_sampled_legs_and_direction_cues(self):
        generator = DistDispGenerator()
        for kind in ("One Dimensional", "Two Dimensional"):
            for level in ("Easy", "Medium", "Hard"):
                with self.subTest(kind=kind, level=level):
                    problem = generator.choose_problem_dict(kind, level)
                    section = {"problems": [problem]}
                    answers = problem["answers"].copy()
                    original_groups = organizer_groups(problem)
                    prepare_mechanics_section(section, "Distance & Displacement", kind)
                    prepare_section(section, kind)
                    self.assertEqual(problem["worksheet_organizer"], original_groups)
                    self.assertEqual(problem["answers"], answers)
                    self.assertIn("For zero displacement", section["section_instructions"])
                    pattern = emphasis_pattern(tuple(problem["emphasis_terms"]))
                    for direction, length in problem["diagram_data"]:
                        leg = f"{length} m {direction.lower()}"
                        for version in ("question", "simple_question"):
                            self.assertIn(leg, problem[version])
                            matches = [m.group() for m in pattern.finditer(problem[version])]
                            self.assertIn(direction.lower(), matches)
                            self.assertIn(f"{length} m", matches)


if __name__ == "__main__":
    unittest.main()
