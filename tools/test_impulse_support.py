"""Check the shared planning fields and paper wording for Impulse."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.generators.momentum_generators.impulse_generator import ImpulseGenerator
from utils.impulse_support import INITIAL_DIRECTION_CONVENTION, organizer_groups
from utils.problem_payload import payload_from_dict
from xtrct_docs.momentum_activity_adapter import prepare_momentum_section
from xtrct_docs.payload_adapter import DocumentGenerator
from xtrct_docs.print_organizer import organizer_kind
from xtrct_docs.worksheet_emphasis import emphasis_pattern


def practice_groups(problem):
    payload = payload_from_dict(problem)
    return organizer_groups({
        **payload.extras, "problem_type": payload.problem_type, "difficulty": payload.difficulty,
        "units": payload.units, "diagram_data": payload.diagram_data,
    })


class ImpulseSupportTests(unittest.TestCase):
    @patch("utils.generators.momentum_generators.impulse_generator.random_noun", return_value="record player")
    def test_numeric_targets_preserve_identity_givens_and_answer(self, _):
        generator = DocumentGenerator(ImpulseGenerator())
        for kind in ("Impulse", "Change in Momentum"):
            for difficulty in ("Easy", "Medium", "Hard"):
                for target in generator.targets(kind, difficulty):
                    with self.subTest(kind=kind, difficulty=difficulty, target=target["id"]):
                        section = generator.section("Impulse", kind, difficulty, target["id"], count=1)()[0]
                        problem, = section["problems"]
                        before = payload_from_dict(problem)
                        expected_groups = practice_groups(problem)
                        prepare_momentum_section(section, "Impulse", kind, difficulty)
                        after = payload_from_dict(problem)

                        self.assertEqual(after.answers, before.answers)
                        self.assertEqual(after.units, before.units)
                        self.assertEqual(organizer_kind(after.extras), "worksheet_organizer")
                        self.assertEqual(after.extras["worksheet_organizer"], expected_groups)
                        simpler = after.extras["simple_question"]
                        self.assertEqual("record player" in before.question, "record player" in simpler)
                        target_name = before.units[0].lower().split(" (")[0]
                        self.assertTrue(f"Find the {target_name}" in simpler
                                        or f"Find the signed {target_name}" in simpler)
                        for label, value in before.extras["givens"].items():
                            unit = label.split(" (")[1].rstrip(")").replace("Ns", "N·s")
                            self.assertIn(f"= {value} {unit}", simpler)
                        self.assertNotRegex(str(expected_groups), r"\d")
                        terms = emphasis_pattern(tuple(after.extras["emphasis_terms"]))
                        for phrase in ("speeds up", "slows down", "increases by", "decreases by"):
                            if phrase in before.question:
                                self.assertIn(phrase, terms.findall(after.question))

    def test_multiple_choice_preserves_diagram_and_answer_order_including_reversal(self):
        generator = DocumentGenerator(ImpulseGenerator())
        kind = "Change in Momentum (Multiple Choice)"
        for difficulty in ("Easy", "Medium", "Hard"):
            with self.subTest(difficulty=difficulty):
                with patch("utils.generators.momentum_generators.impulse_generator.random.random", return_value=0):
                    section = generator.section("Impulse", kind, difficulty, count=1)()[0]
                problem, = section["problems"]
                expected_diagram = deepcopy(problem["diagram_data"])
                expected_groups = practice_groups(problem)
                expected_options = problem["button_options"][0].copy()
                expected_answer, = problem["answers"]
                prepare_momentum_section(section, "Impulse", kind, difficulty)
                after = payload_from_dict(problem)

                self.assertEqual(after.diagram_data, expected_diagram)
                self.assertEqual(after.extras["worksheet_organizer"], expected_groups)
                self.assertEqual(organizer_kind(after.extras), "worksheet_organizer")
                for key in ("section_instructions", "simple_instructions"):
                    self.assertIn("Right is positive.", section[key])
                self.assertLess(len(section["simple_instructions"]), len(section["section_instructions"]))
                part, = after.extras["worksheet_parts"]
                self.assertTrue(part["stacked"])
                self.assertEqual([option[3:] for option in part["choices"]], expected_options)
                self.assertEqual(after.answers, [part["choices"][expected_options.index(expected_answer)]])
                pattern = emphasis_pattern(tuple(after.extras["emphasis_terms"]), automatic=False)
                self.assertTrue(pattern.search(after.question))
                if difficulty == "Hard":
                    self.assertLess(after.diagram_data["after_value"], 0)
                    self.assertIn("Force × time for a choice (N·s)", expected_groups[-1][1])
                self.assertNotRegex(str(expected_groups), r"\d")

    def test_legacy_problem_without_planning_metadata_has_no_custom_groups(self):
        self.assertEqual(organizer_groups({"problem_type": "Impulse"}), [])

    def test_slowdown_and_stop_use_signed_targets_and_one_shared_sign_convention(self):
        generator = ImpulseGenerator()
        for difficulty, target, values, expected in (
            ("Medium", "force", [3, 9, 3, 2], -9),
            ("Medium", "change in velocity", [3, 9, 3, 2], -6),
            ("Hard", "force", [3, 9, 3, 3], -9),
            ("Hard", "final velocity", [3, 9, 3, 3], 0),
        ):
            with self.subTest(difficulty=difficulty, target=target):
                module = "utils.generators.momentum_generators.impulse_generator"
                with (patch(f"{module}.random.randint", side_effect=values),
                      patch(f"{module}.random.choice", return_value=(-1, "decreases"))):
                    problem = generator.impulse_q(difficulty, solve_for=target)
                self.assertEqual(problem["answers"], [expected])
                self.assertIn(f"signed {target}", problem["question"])
                self.assertIn(INITIAL_DIRECTION_CONVENTION, problem["question"])
                if difficulty == "Hard" and target == "force":
                    self.assertIn("to 0 m/s", problem["question"])
                section = {"problems": [problem, deepcopy(problem)]}
                prepare_momentum_section(section, "Impulse", "Impulse", difficulty)
                self.assertEqual(section["section_instructions"], INITIAL_DIRECTION_CONVENTION)
                for printed in section["problems"]:
                    for field in ("question", "simple_question"):
                        self.assertIn(f"signed {target}", printed[field])
                        self.assertNotIn(INITIAL_DIRECTION_CONVENTION, printed[field])

    def test_decreasing_momentum_uses_a_signed_answer(self):
        generator = ImpulseGenerator()
        kind = "Change in Momentum"
        for target, expected in (("change in momentum", -12), ("change in velocity", -3)):
            with self.subTest(target=target):
                module = "utils.generators.momentum_generators.impulse_generator"
                with (patch(f"{module}.random.randint", side_effect=[4, 8, 3]),
                      patch(f"{module}.random.choice", return_value=(-1, "slows down"))):
                    problem = generator.change_in_momentum("Medium", solve_for=target)
                self.assertEqual(problem["answers"], [expected])
                self.assertIn(f"signed {target}", problem["question"])
                section = {"problems": [problem]}
                prepare_momentum_section(section, "Impulse", kind, "Medium")
                self.assertEqual(section["section_instructions"], INITIAL_DIRECTION_CONVENTION)
                self.assertIn(f"signed {target}", problem["simple_question"])


if __name__ == "__main__":
    unittest.main()
