"""Exercise worksheet controls through Streamlit without requiring a PDF converter."""
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from docx import Document
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.worksheet_ui import INHERIT
from xtrct_docs.print_organizer import organizer_kind


PREFIX = "forces_worksheet_"
SCRIPT = """
import streamlit as st
from utils.worksheet_ui import render_forces_worksheet
st.session_state.runs = st.session_state.get('runs', 0) + 1
render_forces_worksheet()
"""


class WorksheetBuilder(unittest.TestCase):
    def setUp(self):
        renderer = patch("utils.worksheet_ui.libreoffice_path", return_value=None)
        renderer.start()
        self.addCleanup(renderer.stop)

    def test_section_edits_need_one_run_each(self):
        app = AppTest.from_string(SCRIPT).run()
        self.assertFalse(any(s.label == "Document writing space" for s in app.selectbox))
        for run, button, ids in [(2, "add", [0, 1]), (3, "add", [0, 1, 2]),
                                 (4, "remove_1", [0, 2]), (5, "add", [0, 2, 3])]:
            app.button(key=PREFIX + button).click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state.runs, run)
            self.assertEqual(app.session_state[PREFIX + "section_ids"], ids)

    @patch("utils.worksheet_ui.unlocked", return_value=True)
    def test_author_inheritance_and_layout_reuse(self, _access):
        app = AppTest.from_string(SCRIPT)
        app.session_state[PREFIX + "activity"] = "Newton's Second Law"
        app.run()
        app.selectbox(key=PREFIX + "document_spacing").select("Compact").run()
        app.number_input(key=PREFIX + "count").set_value(1).run()
        app.checkbox(key=PREFIX + "organizing_help").check().run()
        app.button(key=PREFIX + "add").click().run()
        second = PREFIX + "section_1_"
        self.assertEqual(app.selectbox(key=second + "spacing").value, INHERIT)
        app.selectbox(key=second + "spacing").select("Standard").run()
        app.number_input(key=second + "count").set_value(1).run()
        app.checkbox(key=second + "organizing_help").check().run()
        app.button(key=PREFIX + "generate").click().run()
        self.assertFalse(app.exception or app.error)
        original = app.session_state[PREFIX + "result"]
        self.assertEqual([layout[0] for layout in original["settings"][1]], ["Compact", "Standard"])
        self.assertEqual(sum("1 customized" in c.value for c in app.caption), 2)
        app.selectbox(key=PREFIX + "document_spacing").select("Extra writing space").run()
        self.assertEqual(app.button(key=PREFIX + "generate").label, "Update layout")
        app.button(key=PREFIX + "generate").click().run()
        result = app.session_state[PREFIX + "result"]
        self.assertEqual(repr(result["sections"]), repr(original["sections"]))
        xml = Document(io.BytesIO(result["docx"])).element.xml
        self.assertIn('w:line="1440"', xml)
        self.assertIn('w:line="720"', xml)
        app.selectbox(key=second + "spacing").select(INHERIT).run()
        app.session_state["worksheet_simple_text"] = True
        app.session_state["worksheet_bold_info"] = True
        app.button(key=PREFIX + "generate").click().run()
        result = app.session_state[PREFIX + "result"]
        self.assertEqual(result["settings"][-2:], (True, True))
        self.assertEqual([layout[0] for layout in result["settings"][1]], ["Extra writing space"] * 2)

    def test_organizer_source(self):
        self.assertEqual(organizer_kind({}), "general")
        for key in ("force_plan", "projectile_plan", "energy_plan", "setup"):
            self.assertEqual(organizer_kind({key: {"test": True}}), key)


if __name__ == "__main__":
    unittest.main()
