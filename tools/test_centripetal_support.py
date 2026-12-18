"""Validate all circular-motion targets through the worksheet export path."""

import io
import unittest
from math import atan, cos, degrees, radians, sin, sqrt, tan

from docx import Document

from utils.centripetal_support import organizer_groups, prepare_section
from utils.generators.forces.centripetal_force_generator import (
    CONICAL, FLAT_CURVE, VERTICAL_POSITIONS, CentripetalForceGenerator,
)
from utils.problem_payload import payload_from_dict
from xtrct_docs.document_creator import create_doc
from xtrct_docs.payload_adapter import DocumentGenerator


def expected_answer(problem):
    """Calculate from the displayed values and geometry without solution metadata."""
    case = problem["extras"]["circular_motion"]
    givens = {label: float(value.rstrip("°").split()[0]) for label, value in case["givens"].items()}
    target = case["target"]
    kind = problem["problem_type"]
    unit = problem["units"][0]
    gravity = 10
    if kind == CONICAL:
        if unit == "°":
            return degrees(atan(givens["Speed"] ** 2 / (givens["Path radius"] * gravity)))
        angle = radians(givens["Angle from the vertical"])
        if unit == "N":
            return givens["Mass"] * gravity / cos(angle)
        return sqrt(givens["String length"] * sin(angle) * gravity * tan(angle))
    radius = givens["Path radius"]
    if kind == FLAT_CURVE:
        if target.startswith("maximum speed"):
            return sqrt(givens["Coefficient of static friction"] * gravity * radius)
        acceleration = givens["Speed"] ** 2 / radius
        return givens["Mass"] * acceleration if unit == "N" else acceleration / gravity
    if target.startswith("minimum speed"):
        return sqrt(gravity * radius)
    weight_component = VERTICAL_POSITIONS[problem["diagram_data"]["position"]] * gravity
    if unit == "N":
        return givens["Mass"] * (givens["Speed"] ** 2 / radius - weight_component)
    force = givens.get("Tension", givens.get("Normal force"))
    return sqrt(radius * (force / givens["Mass"] + weight_component))


class CentripetalSupportTests(unittest.TestCase):
    def test_each_target_preserves_displayed_givens_and_answers(self):
        generator = CentripetalForceGenerator()
        doc_generator = DocumentGenerator(generator)
        sections = []
        for kind in generator.get_problem_types():
            for target in doc_generator.targets(kind, "Medium"):
                with self.subTest(kind=kind, target=target["id"]):
                    section, = doc_generator.section(kind, kind, "Medium", target["id"], count=1)()
                    section["organizing_help"] = True
                    problem, = section["problems"]
                    original = problem["question"]
                    givens = problem["extras"]["circular_motion"]["givens"]
                    expected = expected_answer(problem)
                    self.assertAlmostEqual(problem["answers"][0], expected, places=5)
                    prepare_section(section, kind)
                    self.assertNotIn("Use $g", problem["question"])
                    self.assertIn("Use $g", section["section_instructions"])
                    for value in givens.values():
                        self.assertIn(value, original)
                        self.assertIn(value, problem["simple_question"])
                    extras = payload_from_dict(problem).extras
                    self.assertEqual(organizer_groups({**extras, "problem_type": kind}),
                                     problem["worksheet_organizer"])
                    self.assertEqual(problem["worksheet_organizer"][0][1], list(givens))
                    sections.append(section)
        output = io.BytesIO()
        create_doc("Circular motion", lambda: sections, 1, simple_text=True, bold_info=True,
                   output_path=output, open_document=False, include_answer_key=False)
        doc = Document(output)
        self.assertEqual(len(doc.inline_shapes), 12)
        for table in doc.tables:
            self.assertIn("Organizing help", table.cell(0, 0).text)


if __name__ == "__main__":
    unittest.main()
