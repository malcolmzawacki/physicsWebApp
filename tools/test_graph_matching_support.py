"""Check that the organizer and reading options preserve graph matching cases."""
from io import BytesIO
import unittest

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.shared import Pt

from utils.graph_matching_support import organizer_groups, prepare_section
from xtrct_docs.matching_graph_adapter import WorksheetMatchingGraphs


class GraphMatchingSupportTests(unittest.TestCase):
    def test_support_preserves_choices_and_answers_in_both_orders(self):
        generator = WorksheetMatchingGraphs()
        for kind, given_graph, target_graph, first_field in (
            ("Position-Time First", "position–time", "velocity–time", "Slope of given graph"),
            ("Velocity-Time First", "velocity–time", "position–time", "Sign of velocity"),
        ):
            with self.subTest(kind=kind):
                problems = [generator.choose_problem_dict(kind, "Standard") for _ in range(6)]
                cases = [(p["diagram_data"], p["answers"][:]) for p in problems]
                section = {"problems": problems}
                prepare_section(section, kind)
                self.assertIn(f"Look at the {given_graph} graph", section["simple_instructions"])
                self.assertIn(f"Which {target_graph} graph", section["simple_instructions"])
                self.assertIn(f"{target_graph} graph", section["emphasis_terms"])

                for problem, (diagram, answer) in zip(problems, cases):
                    self.assertIs(problem["diagram_data"], diagram)
                    self.assertEqual(problem["answers"], answer)
                    self.assertEqual(problem["question"], "Answer: ______")
                    groups = organizer_groups({"problem_type": kind})
                    self.assertEqual(problem["worksheet_organizer"], groups)
                    self.assertEqual(len(groups), 1)
                    self.assertEqual(len(groups[0][1]), 3)
                    self.assertEqual(groups[0][1][0], first_field)

    def test_legacy_practice_payload_without_graph_order_has_no_organizer(self):
        self.assertEqual(organizer_groups({}), [])

    def test_graph_fits_picture_paragraph_with_organizer_enabled(self):
        from utils.worksheet_ui import generate_sections, render_document

        sections = generate_sections([
            ("Matching Motion Graphs", "Position-Time First", "Standard", "mixed", 1),
        ])
        doc_bytes = render_document(sections, "None", False,
                                    section_layouts=[("None", False, False, True)])
        document = Document(BytesIO(doc_bytes))
        cell = document.tables[0].cell(0, 0)
        self.assertIn("Organizing help", cell.text)
        picture_paragraph, = [p for p in cell.paragraphs if p._p.xpath(".//w:drawing")]
        self.assertEqual(picture_paragraph.paragraph_format.line_spacing_rule, WD_LINE_SPACING.SINGLE)
        self.assertEqual(picture_paragraph.paragraph_format.space_before, Pt(4))


if __name__ == "__main__":
    unittest.main()
