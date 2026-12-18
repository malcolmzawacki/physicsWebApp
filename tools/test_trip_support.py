"""Check organizers and alternate wording on all multi-leg Constant Motion recipes."""
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.generators.kinematics.const_motion_generator import ConstantMotionGenerator
from utils.trip_support import organizer_groups, prepare_section


class TripSupport(unittest.TestCase):
    def test_all_trip_modes_and_levels(self):
        generator = ConstantMotionGenerator()
        for kind in ("Average Speed", "Average Velocity", "Combined Constant Motion"):
            for level in ("Easy", "Medium", "Hard"):
                with self.subTest(kind=kind, level=level):
                    problem = generator.choose_problem_dict(kind, level)
                    noun, legs = problem["worksheet_trip"]
                    answers = problem["answers"].copy()
                    units = problem["units"].copy()
                    directional = kind != "Average Speed"
                    practice = organizer_groups(problem)
                    self.assertEqual(len(practice), 4 if level == "Hard" else 3)
                    self.assertEqual(len(practice), len(legs) + 1)
                    self.assertEqual("right is positive" in practice[0][0], directional)
                    self.assertEqual("Signed displacement (m)" in practice[0][1], directional)
                    self.assertEqual("Net displacement (m)" in practice[-1][1], directional)
                    self.assertEqual("Total distance (m)" in practice[-1][1], kind != "Average Velocity")

                    section = {"problems": [problem]}
                    prepare_section(section, kind)
                    self.assertEqual(problem["answers"], answers)
                    self.assertEqual(problem["units"], units)
                    self.assertEqual("right as positive" in section["section_instructions"], directional)
                    self.assertEqual(problem["worksheet_organizer"][0][0], "Leg 1")
                    for text in (problem["question"], problem["simple_question"]):
                        self.assertIn(noun, text)
                        for leg in legs:
                            self.assertIn(leg, text)
                    for fields in (labels for _, labels in problem["worksheet_organizer"]):
                        self.assertTrue(all(not any(ch.isdecimal() for ch in label) for label in fields))

    def test_constant_speed_keeps_graded_setup(self):
        problem = ConstantMotionGenerator().choose_problem_dict("Constant Speed", "Easy")
        self.assertEqual(organizer_groups(problem), [])
        original = problem.copy()
        prepare_section({"problems": [problem]}, "Constant Speed")
        self.assertEqual(problem, original)
        self.assertIn("setup", problem["extras"])

    def test_combined_trip_organizer_prints_blank_fields(self):
        from docx import Document
        from utils.worksheet_ui import generate_sections, render_document

        sections = generate_sections([("Constant Motion", "Combined Constant Motion", "Hard", "mixed", 2)])
        data = render_document(sections, "None", False, section_layouts=[("None", False, False, True)],
                               simple_text=True, bold_info=True)
        doc = Document(io.BytesIO(data))
        directions = [p.text for p in doc.paragraphs]
        self.assertEqual(sum("Take right as positive." in p for p in directions), 1)
        for block in doc.tables:
            blank_tables = block.cell(0, 0).tables
            self.assertEqual(len(blank_tables), 4)
            self.assertEqual([cell.text.strip() for cell in blank_tables[0].rows[0].cells],
                             ["Signed displacement (m)", "Signed velocity (m/s)", "Time (s)"])
            self.assertEqual([cell.text.strip() for cell in blank_tables[-1].rows[0].cells],
                             ["Total time (s)", "Total distance (m)", "Net displacement (m)"])


if __name__ == "__main__":
    unittest.main()
