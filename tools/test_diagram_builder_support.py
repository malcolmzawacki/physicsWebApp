"""Verify diagram construction planning and worksheet reading support."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import unittest

from docx import Document
from streamlit.testing.v1 import AppTest

from utils.diagram_builder_support import organizer_groups
from utils.force_diagram_match import CASES, CASE_BY_ID
from utils.worksheet_ui import generate_sections, render_document
from xtrct_docs.dynamics_activity_adapter import WorksheetForceDiagramBuilder
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.worksheet_emphasis import emphasis_pattern


class DiagramBuilderSupportTests(unittest.TestCase):
    def test_worksheet_reading_support_preserves_every_case_and_blank_diagram(self):
        kind = "All contexts"
        generator = WorksheetForceDiagramBuilder()
        problems = [generator.choose_problem_dict(kind, "Standard") for _ in CASES]
        originals = deepcopy(problems)
        section = {"problems": problems}
        prepare_mechanics_section(section, "Free-Body Diagram Builder", kind)
        self.assertLess(len(section["simple_instructions"]), len(section["section_instructions"]))
        self.assertIn("Draw and label", section["simple_instructions"])
        self.assertIn("on each axis", section["simple_instructions"])
        self.assertEqual({p["worksheet_case"]["case_id"] for p in problems}, set(CASE_BY_ID))
        for before, problem in zip(originals, problems, strict=True):
            case = CASE_BY_ID[problem["worksheet_case"]["case_id"]]
            self.assertEqual({key: problem[key] for key in before}, before)
            self.assertEqual(problem["diagram_data"]["panels"], [{"kind": "blank", "data": None, "label": ""}])
            self.assertEqual(problem["worksheet_organizer"], organizer_groups())
            emphasis = emphasis_pattern(tuple(problem["emphasis_terms"]))
            self.assertIn(f"Target: {case.scenario.target}", emphasis.findall(problem["question"]))

    def test_export_keeps_drawing_spaces_and_adds_blank_planning_fields(self):
        sections = generate_sections([("Free-Body Diagram Builder", "All contexts", "Standard", "mixed", 2)])
        data = render_document(sections, "None", False, section_layouts=[("None", False, False, True)],
                               simple_text=True, bold_info=True)
        document = Document(BytesIO(data))
        self.assertEqual(len(document.inline_shapes), 2)
        self.assertIn(sections[0]["simple_instructions"], [p.text for p in document.paragraphs])
        labels = organizer_groups()[0][1]
        for block in document.tables:
            tables = block.cell(0, 0).tables
            grid = next(t for t in tables if [c.text for c in t.rows[0].cells] == labels)
            self.assertEqual([c.text for c in grid.rows[1].cells], ["", "", ""])

    def test_practice_notes_leave_draft_and_checks_untouched_and_reset(self):
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root / "Home.py"), default_timeout=30)
        app.session_state.router_section = "Dynamics"
        app.session_state.router_activity = "Free-Body Diagram Builder"
        app.run()
        self.assertFalse(app.exception)
        prefix = "force_diagram_builder"
        question_id = app.session_state[f"{prefix}_question_id"]
        position = f"{prefix}_position_{question_id}_down"
        app.multiselect(key=position).set_value(["gravity"]).run()
        attempt = deepcopy(app.session_state[f"{prefix}_attempt"])
        key = f"{prefix}_plan_{question_id}_0_0"
        app.text_input(key=key).set_value("My plan").run()
        self.assertEqual(app.text_input(key=key).value, "My plan")
        self.assertEqual(app.session_state[f"{prefix}_question_id"], question_id)
        self.assertEqual(app.session_state[f"{prefix}_attempt"], attempt)
        self.assertFalse(attempt["checks"])
        next(button for button in app.button if button.label == "Skip question").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input(key=f"{prefix}_plan_{question_id + 1}_0_0").value, "")


if __name__ == "__main__":
    unittest.main()
