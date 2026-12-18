"""Check worksheet reading support across Newton's Second Law variants."""
from copy import deepcopy
import unittest

from utils.generators.force_generator import ForceGenerator
from utils.newton_support import prepare_section
from utils.problem_payload import payload_from_dict
from xtrct_docs.print_organizer import organizer_kind
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class NewtonSupportTests(unittest.TestCase):
    def test_exact_printed_givens_and_targets_preserve_checked_metadata(self):
        generator = ForceGenerator()
        for level in ("Easy", "Medium", "Hard"):
            for variant in (1, 2, 3):
                with self.subTest(level=level, variant=variant):
                    problem = generator.generate_force_question(level, variant=variant)
                    original = deepcopy(problem)
                    section = {"problems": [problem]}
                    prepare_section(section, "Newton's Second Law")
                    self.assertEqual(problem["extras"], original["extras"])
                    self.assertEqual(problem["answers"], original["answers"])
                    if level == "Easy":
                        self.assertEqual(organizer_kind(payload_from_dict(problem).extras), "setup")
                        setup = problem["extras"]["setup"]
                        values = [field["value"] for field in setup["fields"].values() if field["status"] == "given"]
                        self.assertNotIn("simple_instructions", section)
                    else:
                        self.assertEqual(organizer_kind(payload_from_dict(problem).extras), "force_plan")
                        self.assertIn("g = 10 m/s²", section["simple_instructions"])
                        plan = problem["extras"]["force_plan"]
                        values = list(plan["given"].values())
                    lines = problem["simple_question"].splitlines()
                    self.assertEqual(len(lines), len(values) + 1)
                    for value, line in zip(values, lines[:-1]):
                        self.assertIn(f"{value:.2f}", line)
                    for target in original["units"]:
                        self.assertIn(target.partition(" (")[0].lower(), lines[-1])
                    pattern = emphasis_pattern(tuple(problem["emphasis_terms"]), automatic=False)
                    self.assertEqual(pattern.findall(lines[-1]),
                                     [target.partition(" (")[0].lower() for target in original["units"]])
                    if level != "Easy" and variant != 1:
                        coefficient = f"{plan['given']['Coefficient of friction']:.2f}"
                        self.assertIn(coefficient, pattern.findall(problem["question"]))
