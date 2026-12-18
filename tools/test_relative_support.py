"""Check reading and planning support across the Relative Motion catalog."""
from copy import deepcopy
import io
from pathlib import Path
import sys
import unittest

from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.generators.kinematics.relative_motion_generator import RelativeMotionGenerator
from utils.problem_payload import payload_from_dict
from utils.relative_support import organizer_groups, prepare_section
from xtrct_docs.document_creator import create_doc


class RelativeMotionSupport(unittest.TestCase):
    def test_all_modes_and_targets_preserve_given_quantities(self):
        generator = RelativeMotionGenerator()
        for kind in generator.TYPES:
            for difficulty in generator.DIFFICULTIES:
                case = generator.build_case(kind, difficulty)
                problems = [generator.render_case(case, target)
                            for target in ("result", *generator.eligible_unknowns(case))]
                original = deepcopy(problems)
                section = {"problems": problems}
                prepare_section(section, kind)
                self.assertIn(case["context"], section["section_instructions"])
                for problem, before in zip(problems, original):
                    with self.subTest(kind=kind, difficulty=difficulty, target=problem["units"]):
                        self.assertEqual(problem["answers"], before["answers"])
                        self.assertEqual(problem["extras"]["givens"], before["extras"]["givens"])
                        self.assertEqual(payload_from_dict(problem).extras["worksheet_organizer"],
                                         organizer_groups(before))
                        self.assertNotIn(case["context"], problem["simple_question"])
                        self.assertNotIn(case["context"], problem["question"])
                        for row in before["diagram_data"]:
                            value = "?" if row["value"] is None else f"{row['value']:+g}"
                            self.assertIn(f"{row['label']}: {value} m/s", problem["simple_question"])
                            self.assertNotIn(row["label"], problem["emphasis_terms"])
                        if case["kind"] != "velocity":
                            self.assertIn(f"{case['gap']:g} m to the right of A", problem["simple_question"])
                        if case["kind"] == "separation":
                            self.assertIn(f"After {case['time']:g} s", problem["simple_question"])
                            self.assertIn("have not passed each other", problem["simple_question"])
                        groups = dict(problem["worksheet_organizer"])
                        self.assertEqual(groups["Find"], before["units"])
                        fields = groups["Given velocities in their named frames"]
                        self.assertEqual(len(fields), len(set(fields)))
                        for row in before["diagram_data"]:
                            self.assertEqual(row["label"] + " (m/s)" in fields, row["value"] is not None)

    def test_printed_measurements_stand_out_against_regular_frame_labels(self):
        generator = RelativeMotionGenerator()
        kind = "Combined"
        problem = generator.render_case(generator.build_case(kind, "Hard"))
        section = {"heading": "Relative Motion", "gap": 0, "problems": [problem]}
        prepare_section(section, kind)
        rows = problem.pop("diagram_data")
        for simple in (False, True):
            stream = io.BytesIO()
            create_doc("Motion", lambda: [section], 1, simple_text=simple,
                       bold_info=True, output_path=stream, open_document=False)
            paragraphs = Document(stream).tables[0].cell(0, 0).paragraphs
            bold = [run.text for p in paragraphs for run in p.runs if run.bold]
            for row in rows:
                self.assertFalse(any(row["label"] in text for text in bold))
                self.assertIn(f"{row['value']:+g} m/s", bold)
            self.assertTrue(any(text.lower().startswith("find") and "relative to" in text.lower()
                                for text in bold), bold)


if __name__ == "__main__":
    unittest.main()
