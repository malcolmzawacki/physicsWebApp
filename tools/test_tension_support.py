"""Check Tension reading options and optional equilibrium organizers."""
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from docx import Document

from utils.generators.forces.tension_generator import TensionGenerator
from utils.tension_support import organizer_groups
from utils.worksheet_ui import generate_sections, render_document


class TensionSupportTests(TestCase):
    def test_all_levels_preserve_the_sampled_tension_question(self):
        generator = TensionGenerator()
        for level in ("Easy", "Medium", "Hard"):
            with self.subTest(level=level):
                case = generator.tension_scenario(level)
                with patch.object(TensionGenerator, "tension_scenario", return_value=case):
                    section, = generate_sections([("Tension", "Suspension", level, "mixed", 1)])
                problem, = section["problems"]
                self.assertEqual(problem["answers"], [case["tension 1"], case["tension 2"]])
                self.assertEqual(problem["diagram_data"], None)
                self.assertIn("Find the tension in each wire.", section["section_instructions"])
                self.assertIn(f"{case['mass']} kg", problem["simple_question"])
                for wire in (1, 2):
                    direction = case[f"tension {wire} direction"].replace(" and to the ", "-")
                    self.assertIn(direction, problem["emphasis_terms"])
                    self.assertIn(f"Wire {wire}: {case[f'theta {wire}']}° {direction}",
                                  problem["simple_question"])
                self.assertEqual(problem["worksheet_organizer"], organizer_groups({"problem_type": "Suspension"}))

    def test_blank_organizer_and_optional_sketch_in_word(self):
        sections = generate_sections([("Tension", "Suspension", "Medium", "mixed", 1)])
        data = render_document(sections, "None", False, simple_text=True, bold_info=True,
                               section_layouts=[("None", True, False, True)])
        doc = Document(BytesIO(data))
        self.assertEqual(len(doc.inline_shapes), 1)
        _, *organizers = doc.tables[0].cell(0, 0).tables
        self.assertEqual(len(organizers), 3)
        for table in organizers:
            for row in table.rows[1::2]:
                self.assertTrue(all(not cell.text for cell in row.cells))
