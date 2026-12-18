"""Check Atwood worksheet givens and planning across all target branches."""
import unittest
from unittest.mock import patch

from utils.atwood_support import KINETIC_DIRECTION, organizer_groups, prepare_section
from utils.generators.forces.atwood_generator import AtwoodGenerator
from utils.problem_payload import payload_from_dict


class AtwoodSupportTests(unittest.TestCase):
    def test_reading_variants_keep_the_displayed_givens_and_target_order(self):
        gen = AtwoodGenerator()
        families = (
            ("Static Friction Half Atwood", gen.static_half_atwood,
             ("tension", "mass 1", "mass 2", "coefficient of friction")),
            ("Frictionless Half Atwood", gen.frictionless_half_atwood,
             ("tension", "mass 1", "mass 2", "acceleration")),
            ("Kinetic Friction Half Atwood", gen.kinetic_half_atwood,
             ("acceleration and tension", "acceleration and coefficient", "coefficient and tension",
              "mass 2 and acceleration", "mass 2 and tension", "mass 2 and coefficient",
              "mass 1 and acceleration", "mass 1 and tension", "mass 1 and coefficient", "mass 1 and mass 2")),
        )
        amount_format = {"m1": "g", "m2": "g"}
        for kind, generate, targets in families:
            for target in targets:
                for index in range(3):
                    with self.subTest(kind=kind, target=target, index=index), patch(
                        "utils.generators.forces.atwood_generator.random_noun", return_value="crate"
                    ), patch(
                        "utils.generators.forces.atwood_generator.random.choice", side_effect=lambda values: values[index]
                    ):
                        problem = generate(target)
                        answers = problem["answers"][:]
                        source = problem["question"]
                        section = {"section_instructions": "Use g = 10 m/s².", "problems": [problem]}
                        prepare_section(section, kind)
                        self.assertEqual(problem["answers"], answers)
                        if kind == "Kinetic Friction Half Atwood":
                            self.assertTrue(source.startswith(KINETIC_DIRECTION))
                            self.assertTrue(section["section_instructions"].endswith(KINETIC_DIRECTION))
                            self.assertEqual(problem["question"], source.removeprefix(KINETIC_DIRECTION + " "))
                            self.assertNotIn(KINETIC_DIRECTION, problem["simple_question"])
                        else:
                            self.assertEqual(problem["question"], source)
                        work = payload_from_dict(problem).extras["worksheet_organizer"]
                        self.assertEqual(work, organizer_groups(payload_from_dict(problem).extras))
                        self.assertEqual(len(work[-1][1]), len(answers))
                        expected_given_count = 2 if kind == "Frictionless Half Atwood" else 3
                        if kind == "Static Friction Half Atwood" and target != "tension":
                            expected_given_count = 2
                        self.assertEqual(len(work[0][1]), expected_given_count)
                        for key, value in problem["atwood_reading"]["given"].items():
                            if value is not None:
                                display = format(value, amount_format.get(key, ".4f"))
                                self.assertIn(display, source)
                                self.assertIn(display, problem["simple_question"])
                        if target == "acceleration and coefficient":
                            self.assertEqual(work[-1][1], ["Coefficient of kinetic friction", "Acceleration (m/s²)"])
                        if target == "mass 1 and mass 2":
                            self.assertEqual(work[-1][1], ["Mass on table (kg)", "Hanging mass (kg)"])
                            self.assertIn("Find the first crate mass (on table) (kg) and second crate mass (hanging) (kg).",
                                          problem["simple_question"])
                        for label in problem["units"]:
                            if label.endswith("mass (kg)"):
                                self.assertIn(label.removesuffix(" (kg)"), problem["simple_question"])

    def test_both_wording_modes_print_the_kinetic_direction_once_per_section(self):
        from io import BytesIO
        from docx import Document
        from utils.worksheet_ui import generate_sections, render_document

        kind = "Kinetic Friction Half Atwood"
        sections = generate_sections([("Atwood Machines", kind, "Medium", "mixed", 2)])
        for simpler in (False, True):
            data = render_document(sections, "None", True, simple_text=simpler)
            doc = Document(BytesIO(data))
            self.assertEqual(sum(p.text.count(KINETIC_DIRECTION) for p in doc.paragraphs), 1)
            self.assertTrue(all(KINETIC_DIRECTION not in t.cell(0, 0).text for t in doc.tables))

    def test_legacy_payload_without_givens(self):
        self.assertEqual(organizer_groups({"worksheet_diagram_data": {"m1": 5}}), [])


if __name__ == "__main__":
    unittest.main()
