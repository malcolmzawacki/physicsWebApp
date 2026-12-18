"""Check the paper-specific Momentum tasks against the sampled practice answers."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.generators.momentum_generators.collision_generator import CollisionGenerator
from utils.generators.momentum_generators.impulse_generator import ImpulseGenerator
from utils.generators.momentum_generators.momentum import MomentumGenerator
from utils.problem_payload import payload_from_dict
from xtrct_docs.momentum_activity_adapter import MomentumWorksheet, prepare_momentum_section
from xtrct_docs.payload_adapter import DocumentGenerator


class MomentumWorksheets(unittest.TestCase):
    def test_comparisons_tables_and_graphs(self):
        from utils.worksheet_ui import MOMENTUM_ACTIVITIES
        for activity, factory in MOMENTUM_ACTIVITIES.items():
            if not issubclass(factory, MomentumWorksheet):
                continue
            for level in factory.DIFFICULTIES:
                section = DocumentGenerator(factory()).section("Quiz", factory.topic, level, count=2)()[0]
                prepare_momentum_section(section, activity, factory.topic, level)
                self.assertEqual(section["section_instructions"], factory.instructions)
                for problem in section["problems"]:
                    payload_from_dict(problem)
                    self.assertNotIn(factory.instructions, problem["question"])
                    self.assertNotIn("section_instructions", problem)
                    if "worksheet_table" in problem:
                        self.assertIn("________", str(problem["worksheet_table"]))
                        continue
                    for part, answer in zip(problem["worksheet_parts"], problem["answers"], strict=True):
                        self.assertTrue(part["simple_prompt"])
                        self.assertNotIn(part["prompt"], problem["question"])
                        if part["choices"]:
                            self.assertIn(answer, part["choices"])
                        else:
                            self.assertIsInstance(answer, int)

    def test_numeric_and_diagram_targets(self):
        for activity, factory, levels in (
            ("Momentum", MomentumGenerator, ("Easy",)),
            ("Collisions", CollisionGenerator, ("Easy",)),
            ("Impulse", ImpulseGenerator, ("Easy", "Medium", "Hard")),
        ):
            generator = DocumentGenerator(factory())
            for kind in generator.get_problem_types():
                for level in levels:
                    for target in ["mixed", *(t["id"] for t in generator.targets(kind, level))]:
                        with self.subTest(kind=kind, level=level, target=target):
                            section = generator.section("Quiz", kind, level, target, count=2)()[0]
                            original = [p["answers"][0] for p in section["problems"]]
                            prepare_momentum_section(section, activity, kind, level)
                            for problem, expected in zip(section["problems"], original):
                                payload_from_dict(problem)
                                if problem.get("diagram_data"):
                                    part, = problem["worksheet_parts"]
                                    self.assertTrue(part["stacked"])
                                    self.assertIn(problem["answers"][0], part["choices"])
                                    self.assertEqual(problem["answers"][0][3:], expected)
                                    self.assertIn("Right is positive", section["section_instructions"])
                                else:
                                    self.assertEqual(problem["answers"], [expected])
                                    self.assertTrue(problem["simple_question"])
                                    for value in problem["extras"].get("givens", {}).values():
                                        self.assertIn(str(value), problem["simple_question"])
                                if activity == "Collisions":
                                    self.assertIn("Take right as positive", section["section_instructions"])
                                    self.assertNotIn("Take right as positive", problem["question"])


if __name__ == "__main__":
    unittest.main()
