"""Check that printable Center of Mass adaptations preserve the sampled physics."""

from io import BytesIO
import unittest
from unittest.mock import patch

from docx import Document

from utils.center_mass_support import organizer_groups
from utils.worksheet_ui import TEXT_ONLY_ADAPTERS, generate_sections, render_document


class CenterOfMassSupportTests(unittest.TestCase):
    def test_givens_and_blank_plans_for_both_axes_and_all_levels(self):
        for kind in ("One Dimensional", "Two Dimensional"):
            for level in ("Easy", "Medium", "Hard"):
                with self.subTest(kind=kind, level=level):
                    # The adapter removes its diagram after copying the planning fields.
                    with patch("utils.worksheet_ui.TEXT_ONLY_ADAPTERS",
                               TEXT_ONLY_ADAPTERS - {"Center of Mass"}):
                        sections = generate_sections([("Center of Mass", kind, level, "mixed", 1)])
                    problem = sections[0]["problems"][0]
                    data = problem.pop("diagram_data")
                    masses = data["masses"]
                    groups = organizer_groups({"diagram_data": data})
                    self.assertEqual(problem["worksheet_organizer"], groups)
                    self.assertEqual(len(groups), len(masses) + 1)
                    axes = [data["x_list"]]
                    if "y_list" in data:
                        axes.append(data["y_list"])
                    self.assertEqual(problem["answers"], [
                        sum(mass * coordinate for mass, coordinate in zip(masses, axis)) / sum(masses)
                        for axis in axes
                    ])
                    for mass, coordinates in zip(masses, zip(*axes)):
                        position = f"({coordinates[0]}, {coordinates[1]}) m" if len(axes) == 2 else f"{coordinates[0]} m"
                        for version in ("question", "simple_question"):
                            self.assertIn(f"{mass} kg", problem[version])
                            self.assertIn(position, problem[version])

    def test_print_organizer_is_blank_and_emphasizes_the_coordinate_pair(self):
        sections = generate_sections([("Center of Mass", "Two Dimensional", "Hard", "mixed", 1)])
        document = Document(BytesIO(render_document(
            sections, "None", False, simple_text=True, bold_info=True,
            section_layouts=[("None", False, False, True)],
        )))
        block = document.tables[0].cell(0, 0)
        self.assertEqual(len(block.tables), 5)
        self.assertTrue(all(not c.text for t in block.tables for c in t.rows[1].cells))
        bold_terms = [run.text for p in block.paragraphs for run in p.runs if run.bold]
        self.assertTrue(all(term in bold_terms for term in sections[0]["problems"][0]["emphasis_terms"]))


if __name__ == "__main__":
    unittest.main()
