"""Worksheet content, UI lifecycle, and optional real LibreOffice integration."""
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest
import threading
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from docx import Document
from PIL import Image
from streamlit.testing.v1 import AppTest
from utils.worksheet_ui import build_worksheet, generate_sections, render_document, PREFIX
from xtrct_docs.pdf_converter import _run_converter, _conversion_slot
from xtrct_docs.pdf_converter import docx_to_pdf, libreoffice_path, PdfConversionError
from xtrct_docs.pdf_preview import page_summary, render_page


class Worksheets(unittest.TestCase):
    def worksheet_session(self, author=False):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30)
        if author:
            app.query_params["author"] = "1"
        app.session_state["router_section"] = "Momentum"
        app.session_state["router_activity"] = "Create a worksheet"
        app.run()
        self.assertFalse(app.exception)
        return app

    @patch.dict(os.environ, {"WORKSHEET_AUTHOR_PASSWORD": ""})
    def test_author_link_alone_grants_nothing(self):
        app = self.worksheet_session(author=True)
        self.assertFalse(any(i.label.startswith("Worksheet") for i in app.text_input))
        self.assertTrue(any("not configured" in c.value for c in app.caption))

    @patch.dict(os.environ, {"WORKSHEET_AUTHOR_PASSWORD": "test-only-example"})
    @patch("utils.worksheet_ui.libreoffice_path", return_value=None)
    def test_worksheet_author_isolated_session_and_titles(self, _renderer):
        from utils.worksheet_author import EXPIRES, PASSWORD, RETRY
        prefix = "momentum_worksheet_"
        app = self.worksheet_session(author=True)

        def login(password):
            app.text_input(key=PASSWORD).set_value(password)
            next(b for b in app.button if b.label == "Unlock author mode").click().run()
            self.assertFalse(app.exception)

        with patch("utils.worksheet_author.time") as clock:
            clock.monotonic.return_value = 10
            login("wrong")
            self.assertFalse(EXPIRES in app.session_state)
            self.assertTrue(app.button(key=prefix + "generate").disabled)
            login("test-only-example")
            self.assertFalse(EXPIRES in app.session_state)
        app.session_state[RETRY] = 0
        login("test-only-example")
        self.assertNotIn(PASSWORD, app.session_state)
        self.assertFalse(any("AUTHOR MODE ENABLED" in w.value for w in app.warning))
        app.selectbox(key=prefix + "activity").select("Collisions").run()
        app.button(key=prefix + "generate").click().run()
        self.assertEqual([b.label for b in app.get("download_button")], ["Download Word document"])
        original = repr(app.session_state[prefix + "result"]["sections"])
        app.text_input(key=prefix + "title").set_value("Quiz 4 — Momentum")
        app.text_input(key=prefix + "heading_0").set_value("Carts on a track").run()
        self.assertEqual(app.button(key=prefix + "generate").label, "Update layout")
        self.assertFalse(app.get("download_button"))
        app.button(key=prefix + "generate").click().run()
        result = app.session_state[prefix + "result"]
        self.assertEqual(repr(result["sections"]), original)
        document = Document(io.BytesIO(result["docx"]))
        headings = [p.text for p in document.paragraphs]
        self.assertEqual(headings[0], "Quiz 4 — Momentum")
        self.assertEqual(headings.count("Section 1: Carts on a track"), 2)
        student = self.worksheet_session()
        self.assertTrue(student.button(key=prefix + "generate").disabled)
        self.assertFalse(any(i.label.startswith("Worksheet") for i in student.text_input))
        app.button(key="worksheet_author_lock").click().run()
        self.assertFalse(EXPIRES in app.session_state)
        self.assertFalse(app.get("download_button"))
        login("test-only-example")
        app.session_state[EXPIRES] = 1
        app.run()
        self.assertFalse(app.exception)
        self.assertFalse(app.get("download_button"))
        self.assertFalse(any(i.label == "Worksheet title" for i in app.text_input))

    @patch("utils.worksheet_ui.libreoffice_path", return_value=None)
    @patch("utils.worksheet_ui.unlocked", return_value=True)
    def test_reading_settings_preserve_questions(self, _access, _renderer):
        app = self.worksheet_session()
        prefix = "momentum_worksheet_"
        app.selectbox(key=prefix + "activity").select("Momentum Comparisons").run()
        app.number_input(key=prefix + "count").set_value(2).run()
        app.button(key=prefix + "generate").click().run()
        original = app.session_state[prefix + "result"]
        next(b for b in app.button if b.label == "Worksheet settings").click().run()
        for option in app.checkbox:
            if option.label in ("Use simpler wording", "Bold key information"):
                self.assertFalse(option.value)
                option.check()
        next(b for b in app.button if b.label == "Apply settings").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.button(key=prefix + "generate").label, "Update layout")
        app.button(key=prefix + "generate").click().run()
        updated = app.session_state[prefix + "result"]
        self.assertEqual(updated["settings"][-2:], (True, True))
        self.assertEqual(original["sections"], updated["sections"])
        for result, prompt in [(original, "Rank for cart A"), (updated, "Cart A rank")]:
            doc = Document(io.BytesIO(result["docx"]))
            direction_key = "simple_instructions" if result is updated else "section_instructions"
            directions = result["sections"][0][direction_key]
            self.assertEqual([p.text for p in doc.paragraphs].count(directions), 1)
            for table in doc.tables:
                stem, label, options, *_ = table.cell(0, 0).paragraphs
                self.assertNotIn(directions, stem.text)
                self.assertEqual(label.text, prompt)
                self.assertTrue(label.runs[0].bold)
                self.assertGreater(options.paragraph_format.left_indent, label.paragraph_format.left_indent)
                self.assertEqual([v.strip() for v in options.text.split("•")], ["1", "2", "3"])
                self.assertTrue(any(r.bold and r.text == "Cart A" for r in stem.runs))
                self.assertFalse(any(r.bold and (" kg" in r.text or "m/s" in r.text) for r in stem.runs))

    def test_emphasis_preserves_text_and_signs(self):
        question = "A 2 kg object moves at -3.5 m/s. Find the momentum."
        sections = [{"heading": "Test", "gap": 0, "problems": [
            {"question": question, "answers": [-7], "units": ["N·s"]}]}]
        doc = Document(io.BytesIO(render_document(sections, "None", False, simple_text=True, bold_info=True)))
        paragraph = doc.tables[0].cell(0, 0).paragraphs[0]
        self.assertEqual(paragraph.text, "1. " + question)
        self.assertEqual([r.text for r in paragraph.runs if r.bold],
                         ["2 kg", "-3.5 m/s", "momentum"])

    def test_activity_emphasis_is_optional_and_literal(self):
        text = "A spring (A+B) moves 4.5 meters. What was its initial velocity?"
        problem = {"question": text, "answers": [1], "units": ["m/s"],
                   "emphasis_terms": ["spring (A+B)"]}
        sections = [{"heading": "Test", "gap": 0, "problems": [problem]}]
        for enabled, auto, expected in [
            (False, True, []),
            (True, True, ["spring (A+B)", "4.5 meters", "initial velocity"]),
            (True, False, ["spring (A+B)"]),
        ]:
            problem["auto_emphasis"] = auto
            doc = Document(io.BytesIO(render_document(sections, "None", False, bold_info=enabled)))
            paragraph = doc.tables[0].cell(0, 0).paragraphs[0]
            self.assertEqual(paragraph.text, "1. " + text)
            self.assertEqual([r.text for r in paragraph.runs if r.bold], expected)

    def test_comparison_labels_keep_contrast(self):
        from utils.worksheet_ui import MOMENTUM_ACTIVITIES
        for name in ("Momentum Comparisons", "Collision Comparisons"):
            kind = MOMENTUM_ACTIVITIES[name]().get_problem_types()[0]
            sections = generate_sections([(name, kind, "Standard", "mixed", 1)])
            for simple in (False, True):
                stems = []
                for enabled in (False, True):
                    data = render_document(sections, "None", False, simple_text=simple, bold_info=enabled)
                    stem = Document(io.BytesIO(data)).tables[0].cell(0, 0).paragraphs[0]
                    stems.append([(r.text, r.bold) for r in stem.runs])
                self.assertEqual(stems[0], stems[1])
                self.assertTrue(any("kg" in text and not bold for text, bold in stems[1]))

    def test_momentum_topics_targets_and_print_choices(self):
        from utils.solve_for import target_options
        from utils.worksheet_ui import MOMENTUM_ACTIVITIES, activity_difficulties
        for activity in ("Momentum", "Impulse", "Collisions"):
            generator = MOMENTUM_ACTIVITIES[activity]()
            for kind in generator.get_problem_types():
                for level in activity_difficulties(activity):
                    targets = target_options(generator, kind, level)
                    for target in ["mixed", *(t["id"] for t in targets)]:
                        with self.subTest(activity=activity, kind=kind, level=level, target=target):
                            sections = generate_sections([(activity, kind, level, target, 1)])
                            question = sections[0]["problems"][0]
                            self.assertTrue(question["answers"])
                            self.assertNotIn("slows down by -", question["question"])
                            if level == "Hard" and target == "impulse-q.final-velocity":
                                self.assertIn(" kg ", question["question"])
                            if kind != "Change in Momentum (Multiple Choice)":
                                self.assertFalse(question.get("diagram_data"))
                                continue
                            original = repr(sections)
                            for spacing in ("None", "Extra writing space"):
                                doc = Document(io.BytesIO(render_document(sections, spacing, True, "Momentum Practice")))
                                self.assertEqual(len(doc.inline_shapes), 1)
                                answer = question["answers"][0]
                                self.assertIn(answer, question["worksheet_parts"][0]["choices"])
                                printed = answer.replace(" Ns", " N·s")
                                self.assertIn(printed, "\n".join(p.text for p in doc.paragraphs))
                                self.assertIn(printed, "".join(doc.tables[0]._tbl.xpath(".//w:t/text()")))
                                self.assertEqual(repr(sections), original)

    def test_momentum_shortcuts(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30).run()
        for activity in ("Momentum", "Impulse", "Collisions"):
            app.session_state["router_section"] = "Momentum"
            app.session_state["router_activity"] = activity
            app.run()
            app.button(key="worksheet_shortcut_" + activity).click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.selectbox(key="momentum_worksheet_activity").value, activity)

    def test_density_options_preserve_content_and_whole_questions(self):
        sections = generate_sections([("Match the Free-Body Diagram", "All contexts", "Standard", "mixed", 2)])
        original = repr(sections)
        prompt_texts = None
        for spacing, inches in [("None", 0), ("Compact", .25), ("Standard", .5), ("Extra writing space", 1)]:
            document = Document(io.BytesIO(render_document(sections, spacing, True)))
            for section in document.sections:
                for margin in (section.top_margin, section.bottom_margin, section.left_margin, section.right_margin):
                    self.assertAlmostEqual(margin.inches, .5)
            normal = document.styles["Normal"].paragraph_format
            self.assertEqual(normal.space_after.pt, 0)
            self.assertEqual(normal.line_spacing, 1)
            current = [table.cell(0, 0).paragraphs[0].text for table in document.tables]
            if prompt_texts is None:
                prompt_texts = current
            self.assertEqual(current, prompt_texts)
            for table in document.tables:
                self.assertTrue(table.rows[0]._tr.xpath('./w:trPr/w:cantSplit'))
                blanks = [p for p in table.cell(0, 0).paragraphs if not p.text and not p._p.xpath('.//w:drawing')]
                self.assertEqual(len(blanks), 1 if inches else 0)
                if inches:
                    self.assertAlmostEqual(blanks[0].paragraph_format.line_spacing.inches, inches)
            self.assertEqual(len(document.inline_shapes), 2)
        self.assertEqual(repr(sections), original)

    def test_choice_table_has_blank_line_separators(self):
        sections = generate_sections([("Recognizing Forces", "All contexts", "Standard", "mixed", 1)])
        document = Document(io.BytesIO(render_document(sections, "None", False)))
        cell = document.tables[0].cell(0, 0)
        self.assertEqual(len(cell.tables), 1)
        self.assertIn("A.", cell.tables[0].cell(0, 0).text)
        spacer = cell.paragraphs[-1]
        self.assertEqual(spacer.text, "")
        self.assertEqual(spacer.paragraph_format.line_spacing.pt, 1)
        self.assertTrue(cell.tables[0].cell(0, 0).text.endswith("\n"))
        self.assertTrue(cell.paragraphs[0].runs[-1]._r.xpath('./w:br'))

    def test_tension_worksheet_prompt_reuses_givens(self):
        from utils.generators.forces.tension_generator import TensionGenerator
        generator = TensionGenerator()
        scenario = generator.tension_scenario("Medium")
        with patch.object(TensionGenerator, "tension_scenario", return_value=scenario):
            practice = generator.suspension_question("Medium")
            problem = generate_sections([("Tension", "Suspension", "Medium", "mixed", 1)])[0]["problems"][0]
        self.assertEqual(problem["answers"], practice["answers"])
        self.assertEqual(problem["optional_tension_diagram"], practice["diagram_data"])
        self.assertIn(f"{scenario['mass']} kg", problem["question"])
        self.assertIn(f"{scenario['theta 1']}°", problem["question"])
        self.assertIn(f"{scenario['theta 2']}°", problem["question"])
        self.assertNotIn("vault", problem["question"])
        self.assertIn("vault", practice["question"])

    def test_tension_labels_fit_print_canvas(self):
        from xtrct_docs.tension_diagram import tension_inset
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        for scenario in ((1, 2), (2, 1), (1, 3), (3, 1), (2, 4), (4, 2)):
            for angles in ((1, 1), (1, 6), (6, 1), (5, 10), (45, 45), (89, 84), (84, 89), (89, 89)):
                fig = tension_inset(dict(scenario=scenario, theta1=angles[0], theta2=angles[1]))
                canvas = FigureCanvasAgg(fig)
                canvas.draw()
                for label in fig.axes[0].texts:
                    box = label.get_window_extent(canvas.get_renderer())
                    margin = .05 * fig.dpi
                    self.assertGreaterEqual(box.x0, margin)
                    self.assertGreaterEqual(box.y0, margin)
                    self.assertLessEqual(box.x1, fig.bbox.width - margin)
                    self.assertLessEqual(box.y1, fig.bbox.height - margin)
                fig.clear()

    def test_atwood_diagrams_hide_undisclosed_values(self):
        from utils.generators.forces.atwood_generator import AtwoodGenerator
        g = AtwoodGenerator()
        for target, key in (("mass 1", "m1"), ("mass 2", "m2"), ("coefficient of friction", "mu_s")):
            problem = g.static_half_atwood(target)
            self.assertIsNone(problem["worksheet_diagram_data"][key])
        for target in ("mass 1 and mass 2", "mass 1 and coefficient", "mass 2 and coefficient"):
            spec = g.kinetic_half_atwood(target)["worksheet_diagram_data"]
            for term, key in (("mass 1", "m1"), ("mass 2", "m2"), ("coefficient", "mu_k")):
                self.assertEqual(spec[key] is None, term in target)
        # Tension can be requested with either mass absent from the prompt.
        for index, expected in ((0, (True, True)), (1, (True, False)), (2, (False, True))):
            with patch("utils.generators.forces.atwood_generator.random.choice", side_effect=lambda choices: choices[min(index, len(choices)-1)]):
                spec = g.frictionless_half_atwood("tension")["worksheet_diagram_data"]
            self.assertEqual((spec["m1"] is not None, spec["m2"] is not None), expected)
        sections = generate_sections([("Atwood Machines", kind, "Medium", "mixed", 2) for kind in g.get_problem_types()])
        before = repr(sections)
        for enabled in (False, True):
            doc = Document(io.BytesIO(render_document(sections, "Compact", True, "Forces Practice", diagrams=enabled)))
            self.assertEqual(len(doc.inline_shapes), 6 if enabled else 0)
            self.assertEqual(repr(sections), before)

    def test_print_hierarchy_and_writable_grids(self):
        sections = generate_sections([("Distance & Displacement", "Two Dimensional", "Hard", "mixed", 1)])
        doc = Document(io.BytesIO(render_document(sections, "None", False,
            section_layouts=[("None", False, True, True)])))
        title, gap, student, heading, instructions = doc.paragraphs[:5]
        self.assertEqual(gap.text, "")
        self.assertTrue(gap.paragraph_format.keep_with_next)
        self.assertEqual([p.style.font.size.pt for p in (title, heading, instructions)], [17, 12, 9.5])
        self.assertEqual(doc.styles["Normal"].font.size.pt, 11)
        self.assertIn("Name:", student.text)
        self.assertIn("Date:", student.text)
        self.assertEqual(len(student.paragraph_format.tab_stops), 3)
        self.assertLess(student.paragraph_format.tab_stops[-1].position.inches, 7)
        grids = doc.tables[0].cell(0, 0).tables
        self.assertEqual(len(grids), 3)
        for grid in grids:
            self.assertFalse(grid.autofit)
            self.assertEqual(len(grid._tbl.xpath("./w:tblPr/w:tblBorders/*")), 6)
            self.assertEqual(len(grid.rows), 2)
            self.assertGreaterEqual(grid.rows[1].height.inches, .28)
            for cell in grid.rows[0].cells:
                self.assertTrue(cell._tc.xpath("./w:tcPr/w:shd"))
                self.assertTrue(cell.paragraphs[0].runs[0].bold)
            self.assertTrue(all(not cell.text for cell in grid.rows[1].cells))

    def test_momentum_write_in_cells_have_room_for_answers(self):
        sections = generate_sections([("Hit and Stick Momentum Ledger", "Sticking collisions", "Standard", "mixed", 1)])
        doc = Document(io.BytesIO(render_document(sections, "None", False)))
        ledger = doc.tables[0].cell(0, 0).tables[0]
        for row in ledger.rows[1:]:
            self.assertGreaterEqual(row.height.inches, .28)
            self.assertTrue(row.cells[0].text)
            self.assertEqual([cell.text for cell in row.cells[1:]], ["", ""])

    def test_print_organizer_contains_blanks_not_solutions(self):
        problem = {"question": "Find the result.", "answers": [9876.54321], "units": ["Result"],
                   "extras": {"force_plan": {"given": {"Mass (kg)": 1234.56789},
                       "steps": [{"label": "Net force (N)", "answer": 9876.54321, "hint": "SECRET SOLUTION"}]}}}
        sections = [{"heading": "Organizer", "gap": 0, "problems": [problem]}]
        before = repr(sections)
        doc = Document(io.BytesIO(render_document(sections, "Compact", False,
            section_layouts=[("Compact", False, True, True)])))
        xml = doc.element.xml
        self.assertIn("Organizing help", xml)
        self.assertIn("Mass (kg)", xml)
        self.assertIn("Net force (N)", xml)
        self.assertNotIn("9876.54321", xml)
        self.assertNotIn("1234.56789", xml)
        self.assertNotIn("SECRET SOLUTION", xml)
        self.assertEqual(repr(sections), before)
        plain = Document(io.BytesIO(render_document(sections, "Compact", False)))
        self.assertNotIn("Organizing help", plain.element.xml)

    def test_printed_setup_skips_online_entry_instructions(self):
        sections = generate_sections([("Momentum", "Momentum", "Easy", "mixed", 1)])
        for simple in (False, True):
            doc = Document(io.BytesIO(render_document(
                sections, "Compact", False, simple_text=simple,
                section_layouts=[("Compact", False, False, True)])))
            cell = doc.tables[0].cell(0, 0)
            heading = next(p for p in cell.paragraphs if p.text == "Organizing help")
            self.assertEqual(heading._p.getnext(), cell.tables[0]._tbl)
            self.assertIn("Mass (kg)", cell.tables[0].rows[0].cells[1].text)
            self.assertTrue(all(not c.text for c in cell.tables[0].rows[1].cells))

    def test_per_section_layout_export(self):
        sections = generate_sections([("Tension", "Suspension", "Medium", "mixed", 2)] * 2)
        original = repr(sections)
        doc = Document(io.BytesIO(render_document(sections, "Standard", True,
            section_layouts=[("Compact", True, False), ("Extra writing space", False, True)])))
        self.assertEqual(len(doc.inline_shapes), 2)
        self.assertEqual(doc.element.xml.count("Final Answers:"), 2)
        self.assertIn('w:line="360"', doc.element.xml)
        self.assertIn('w:line="1440"', doc.element.xml)
        self.assertEqual(repr(sections), original)

    def test_per_section_controls_and_layout_reuse(self):
        app = AppTest.from_string("from utils.worksheet_ui import render_forces_worksheet\nrender_forces_worksheet()")
        prefix = "forces_worksheet_"
        app.session_state["nav_level"] = "advanced"
        app.session_state[prefix + "activity"] = "Tension"
        with patch("utils.worksheet_ui.libreoffice_path", return_value="soffice"), patch(
            "utils.worksheet_ui.docx_to_pdf", return_value=b"fixture"
        ), patch("utils.worksheet_ui.page_summary", return_value={"total": 1, "questions": 1, "answers": 0}), patch(
            "utils.worksheet_ui.render_page", return_value=Image.new("RGB", (10, 10), "white")):
            app.run()
            app.button(key=prefix + "add").click().run()
            second = prefix + "section_1_"
            app.selectbox(key=second + "activity").select("Atwood Machines").run()
            app.button(key=prefix + "generate").click().run()
            original = repr(app.session_state[prefix + "result"]["sections"])
            app.selectbox(key=second + "spacing").select("Extra writing space").run()
            app.checkbox(key=second + "diagrams").check().run()
            app.checkbox(key=second + "answer_boxes").uncheck().run()
            app.checkbox(key=second + "organizing_help").check().run()
            self.assertEqual(app.selectbox(key=prefix + "spacing").value, "None")
            self.assertFalse(app.checkbox(key=prefix + "answer_boxes").value)
            self.assertEqual(app.button(key=prefix + "generate").label, "Update layout")
            app.button(key=prefix + "generate").click().run()
            self.assertEqual(repr(app.session_state[prefix + "result"]["sections"]), original)
            app.button(key=prefix + "remove_0").click().run()
            self.assertEqual(app.selectbox(key=second + "spacing").value, "Extra writing space")
            self.assertFalse(app.exception)

    def test_answer_boxes_are_optional(self):
        sections = generate_sections([("Tension", "Suspension", "Medium", "mixed", 3)])
        default = Document(io.BytesIO(render_document(sections, "None", False)))
        self.assertNotIn("Final Answers:", default.element.xml)
        original = repr(sections)
        keys = []
        for enabled in (True, False):
            doc = Document(io.BytesIO(render_document(sections, "Compact", True,
                "Forces Practice", diagrams=True, answer_boxes=enabled)))
            xml = doc.element.xml
            self.assertEqual(xml.count("Final Answers:"), 3 if enabled else 0)
            self.assertEqual(len(doc.inline_shapes), 3)
            keys.append([p.text for p in doc.paragraphs])
            self.assertEqual(repr(sections), original)
        self.assertEqual(keys[0], keys[1])

    def test_optional_tension_inset_preserves_questions(self):
        sections = generate_sections([("Tension", "Suspension", "Medium", "mixed", 3)])
        original = repr(sections)
        for enabled, count in [(False, 0), (True, 3), (False, 0)]:
            document = Document(io.BytesIO(render_document(sections, "Compact", True, "Forces Practice", diagrams=enabled)))
            self.assertEqual(len(document.inline_shapes), count)
            self.assertEqual(repr(sections), original)
            if enabled:
                self.assertTrue(all(abs(shape.width.inches - 2) < .01 for shape in document.inline_shapes))
                self.assertTrue(all(abs(shape.height.inches - 1.05) < .01 for shape in document.inline_shapes))

    def test_answer_key_numeric_formatting(self):
        from xtrct_docs.document_creator import format_answer_key_value
        for value, expected in [(368.22809458253962, "368.228"), (2.0, "2"),
                                (-12.34567, "-12.346"), (0.125, "0.125"),
                                (0, "0"), (-0.0, "0"), (0.0014, "1.400e-03"), (0.0000123456, "1.235e-05"),
                                ("Slowing Down", "Slowing Down"), ("B", "B")]:
            self.assertEqual(format_answer_key_value(value), expected)
        original = [368.22809458253962, -12.34567]
        sections = [{"heading": "Rounding", "gap": 0, "problems": [
            {"question": "Find both tensions.", "answers": original[:], "units": ["Tension 1 (N)", "Tension 2 (N)"]},
            {"question": "Find the force.", "answers": [original[0]], "units": ["Force (N)"]}]}]
        document = Document(io.BytesIO(render_document(sections, "Compact", True)))
        key = "\n".join(p.text for p in document.paragraphs)
        self.assertIn("Tension 1 (N): 368.228", key)
        self.assertIn("Tension 2 (N): -12.346", key)
        self.assertIn("Force (N): 368.228", key)
        self.assertNotIn(str(original[0]), key)
        self.assertEqual(sections[0]["problems"][0]["answers"], original)

    def test_forces_topics_and_targets(self):
        from utils.worksheet_ui import FORCES_ACTIVITIES, NUMERICAL_FORCES, activity_difficulties
        from utils.solve_for import target_options
        for activity, cls in FORCES_ACTIVITIES.items():
            if activity not in NUMERICAL_FORCES:
                continue
            for kind in cls().get_problem_types():
                for difficulty in activity_difficulties(activity):
                    for target in ["mixed"] + [o["id"] for o in target_options(cls(), kind, difficulty)]:
                        with self.subTest(activity=activity, kind=kind, difficulty=difficulty, target=target):
                            sections = generate_sections([(activity, kind, difficulty, target, 1)])
                            self.assertNotIn(f"{activity}: {activity}", sections[0]["heading"])
                            problem = sections[0]["problems"][0]
                            self.assertTrue(problem["answers"])
                            if activity == "Centripetal Force":
                                self.assertIsNotNone(problem.get("diagram_data"))
                            else:
                                self.assertFalse(problem.get("diagram_data"))
                            document = Document(io.BytesIO(render_document(sections, "Compact", True, "Forces Practice")))
                            if activity == "Centripetal Force":
                                self.assertEqual(len(document.inline_shapes), 1)
                            self.assertIn("Forces Practice", "\n".join(p.text for p in document.paragraphs))

    def test_forces_navigation_and_isolation(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30).run()
        app.session_state["router_section"] = "Dynamics"
        app.session_state["router_activity"] = "Newton's Second Law"
        app.session_state[PREFIX + "count"] = 9
        app.run()
        app.button(key="worksheet_shortcut_Newton's Second Law").click().run()
        self.assertFalse(app.exception)
        from utils.worksheet_ui import CONCEPTUAL_FORCES
        self.assertEqual(app.selectbox(key="forces_worksheet_activity").options, [*CONCEPTUAL_FORCES, "Newton's Second Law"])
        self.assertEqual(app.session_state[PREFIX + "count"], 9)
        app.session_state["nav_level"] = "advanced"
        app.run()
        self.assertIn("Atwood Machines", app.selectbox(key="forces_worksheet_activity").options)
        app.selectbox(key="forces_worksheet_activity").select("Atwood Machines").run()
        self.assertEqual(app.selectbox(key="forces_worksheet_difficulty").options, ["Medium"])
        app.button(key="forces_worksheet_add").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state["forces_worksheet_section_ids"]), 2)

    def test_graph_practice_fixed_full_set(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30).run()
        app.session_state["router_section"] = "Kinematics"
        app.session_state["router_activity"] = "Types of Motion Graphs"
        app.session_state["motion_graph_difficulty_select_unified"] = "Easy"
        app.run()
        self.assertFalse(app.exception)
        self.assertFalse(any(s.label == "Difficulty" for s in app.selectbox))
        self.assertEqual(app.session_state["motion_graph_difficulty"], "Hard")
        app.button(key="worksheet_shortcut_Types of Motion Graphs").click().run()
        self.assertFalse(any(s.label == "Worksheet difficulty" for s in app.selectbox))
        self.assertEqual(app.session_state[PREFIX + "difficulty"], "Hard")
        self.assertFalse(app.exception)

    def test_matching_choices_variety_and_persistence(self):
        from xtrct_docs.matching_graph_adapter import WorksheetMatchingGraphs
        generator = WorksheetMatchingGraphs()
        for order in generator.get_problem_types():
            payloads = [generator.choose_problem_dict(order, "Standard") for _ in range(12)]
            shapes = [p["diagram_data"]["primary"] for p in payloads]
            self.assertEqual(len(set(shapes[:6])), 6)
            self.assertEqual(len(set(shapes[6:])), 6)
            for p in payloads:
                spec = p["diagram_data"]
                self.assertEqual(len(set(spec["choices"])), 3)
                self.assertEqual(spec["choices"]["ABC".index(p["answers"][0])], spec["primary"])
            sections = generate_sections([("Matching Motion Graphs", order, "Standard", "mixed", 2)])
            before = repr([p["diagram_data"] for p in sections[0]["problems"]])
            for spacing in ("Compact", "Standard"):
                doc = Document(io.BytesIO(render_document(sections, spacing, True)))
                self.assertEqual(len(doc.inline_shapes), 2)
                self.assertEqual(repr([p["diagram_data"] for p in sections[0]["problems"]]), before)

    def test_matching_selector_and_difficulty_reset(self):
        app = AppTest.from_string("from utils.worksheet_ui import render_kinematics_worksheet\nrender_kinematics_worksheet()").run()
        app.selectbox(key=PREFIX + "activity").select("Matching Motion Graphs").run()
        self.assertEqual(app.selectbox(key=PREFIX + "difficulty").value, "Standard")
        self.assertTrue(app.selectbox(key=PREFIX + "difficulty").disabled)
        app.selectbox(key=PREFIX + "kind").select("Velocity-Time First").run()
        self.assertFalse(app.exception)
        app.selectbox(key=PREFIX + "activity").select("Constant Motion").run()
        self.assertEqual(app.selectbox(key=PREFIX + "difficulty").value, "Medium")
        self.assertFalse(app.exception)

    def test_graph_variety_and_answer_breaks(self):
        from collections import Counter
        for difficulty, pool_size in (("Easy", 6), ("Medium", 6), ("Hard", 6)):
            sections = generate_sections([("Types of Motion Graphs", "Position-Time Graph", difficulty, "mixed", 5)] * 2)
            shapes = [p["diagram_data"]["graph_type"] for s in sections for p in s["problems"]]
            for start in range(0, len(shapes), pool_size):
                chunk = shapes[start:start + pool_size]
                self.assertEqual(len(set(chunk)), len(chunk))
            counts = Counter(shapes)
            self.assertLessEqual(max(counts.values()) - min(counts.values()), 1)
            self.assertTrue(all(a != b for a, b in zip(shapes, shapes[1:])))
        doc = Document(io.BytesIO(render_document(sections, "Compact", True)))
        entries = [p for p in doc.paragraphs if "Multiple Answers:" in p.text]
        self.assertEqual(len(entries), 10)
        self.assertTrue(all("\nDirection:" in p.text and "\nMotion State:" in p.text for p in entries))

    def test_graph_shapes_answers_and_export_stability(self):
        import matplotlib.pyplot as plt
        import numpy as np
        from xtrct_docs.motion_graph_adapter import WorksheetMotionGraphs
        generator = WorksheetMotionGraphs()
        original_figures = plt.get_fignums()
        for family in generator.get_problem_types():
            for shape in generator.graph_types:
                with patch("xtrct_docs.motion_graph_adapter.random.choice", return_value=shape):
                    problem = generator.choose_problem_dict(family, "Hard")
                figure = generator.generate_diagram(problem["diagram_data"], family, "Hard")
                x, y = figure.axes[0].lines[0].get_data()
                velocity = np.diff(y) / np.diff(x) if family == "Position-Time Graph" else y[1:-1]
                self.assertEqual(problem["answers"][0], "Positive" if np.mean(velocity) > 0 else "Negative")
                speed_change = abs(velocity[-1]) - abs(velocity[0])
                expected = "Constant Velocity" if abs(speed_change) < 1e-8 else "Speeding Up" if speed_change > 0 else "Slowing Down"
                self.assertEqual(problem["answers"][1], expected)
                figure.clear()
            for difficulty, expected_count in (("Easy", 6), ("Medium", 6), ("Hard", 6)):
                with patch("xtrct_docs.motion_graph_adapter.random.choice", side_effect=lambda choices: choices[-1]) as choice:
                    WorksheetMotionGraphs().choose_problem_dict(family, difficulty)
                    self.assertEqual(len(choice.call_args.args[0]), expected_count)
        sections = generate_sections([("Types of Motion Graphs", "Position-Time Graph", "Hard", "mixed", 3)])
        specs = [dict(p["diagram_data"]) for p in sections[0]["problems"]]
        for spacing in ("Compact", "Standard", "Extra writing space"):
            doc = Document(io.BytesIO(render_document(sections, spacing, True)))
            self.assertEqual(len(doc.inline_shapes), 3)
            self.assertEqual([p["diagram_data"] for p in sections[0]["problems"]], specs)
        self.assertEqual(plt.get_fignums(), original_figures)

    def test_new_activities_all_targets_and_diagrams(self):
        from utils.worksheet_ui import ACTIVITIES
        from utils.solve_for import target_options
        for activity in ("Distance & Displacement", "Projectiles", "Relative Motion"):
            generator = ACTIVITIES[activity]()
            for kind in generator.get_problem_types():
                for level in ("Easy", "Medium", "Hard"):
                    for target in ["mixed"] + [o["id"] for o in target_options(generator, kind, level)]:
                        with self.subTest(activity=activity, kind=kind, level=level, target=target):
                            sections = generate_sections([(activity, kind, level, target, 1)])
                            problem = sections[0]["problems"][0]
                            if activity == "Projectiles":
                                self.assertTrue(problem.get("diagram_data"))
                                self.assertTrue(callable(problem.get("diagram_renderer")))
                            else:
                                self.assertIsNone(problem.get("diagram_data"))
                            document = Document(io.BytesIO(render_document(sections, "Standard", True)))
                            self.assertEqual(len(document.inline_shapes), 1 if activity == "Projectiles" else 0)
                            self.assertNotIn("Diagram omitted", document.tables[0].cell(0, 0).text)

    def test_advanced_activity_filter(self):
        app = AppTest.from_string("from utils.worksheet_ui import render_kinematics_worksheet\nrender_kinematics_worksheet()").run()
        self.assertNotIn("Relative Motion", app.selectbox(key=PREFIX + "activity").options)
        app.session_state["nav_level"] = "advanced"
        app.run()
        app.selectbox(key=PREFIX + "activity").select("Relative Motion").run()
        self.assertFalse(app.exception)
        app.session_state["nav_level"] = "high"
        app.run()
        self.assertNotEqual(app.selectbox(key=PREFIX + "activity").value, "Relative Motion")
        self.assertFalse(app.exception)

    def test_mixed_activities_and_constant_variants(self):
        from utils.generators.kinematics.const_motion_generator import ConstantMotionGenerator
        for kind in ConstantMotionGenerator().get_problem_types():
            for difficulty in ("Easy", "Medium", "Hard"):
                sections = generate_sections([("Constant Motion", kind, difficulty, "mixed", 2),
                                              ("Accelerated Motion", "No Time", "Medium", "mixed", 2)])
                document = Document(io.BytesIO(render_document(sections, "Standard", True)))
                self.assertEqual(len(document.tables), 4)
                self.assertIn("Constant Motion", sections[0]["heading"])

    def test_activity_shortcut_routes_to_builder(self):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30).run()
        app.session_state["router_section"] = "Kinematics"
        app.session_state["router_activity"] = "Accelerated Motion"
        app.run()
        self.assertFalse(any(b.key == PREFIX + "generate" for b in app.button))
        app.button(key="worksheet_shortcut_Accelerated Motion").click().run()
        self.assertEqual(app.session_state["router_activity"], "Create a worksheet")
        self.assertEqual(app.selectbox(key=PREFIX + "activity").value, "Accelerated Motion")
        app.selectbox(key=PREFIX + "kind").select("No Time").run()
        app.selectbox(key=PREFIX + "activity").select("Constant Motion").run()
        self.assertEqual(app.selectbox(key=PREFIX + "kind").value, "Constant Speed")
        self.assertFalse(app.exception)

    def test_multiple_sections_and_total_cap(self):
        sections = generate_sections([("No Time", "Easy", "mixed", 15), ("No Distance", "Hard", "mixed", 15)])
        doc = Document(io.BytesIO(render_document(sections, "Standard", True)))
        self.assertEqual(len(doc.tables), 30)
        self.assertTrue(any("Section 2: Accelerated Motion: No Distance" in p.text for p in doc.paragraphs))
        with patch("utils.worksheet_ui.DocumentGenerator.question") as question:
            with self.assertRaises(ValueError):
                generate_sections([("Mixed", "Easy", "mixed", 16)] * 2)
            question.assert_not_called()
        with self.assertRaises(ValueError):
            render_document([{**sections[0], "problems": sections[0]["problems"] * 2 + sections[0]["problems"][:1]}],
                            "None", False)

    def test_waiting_and_busy_recovery(self):
        stages = []
        def convert(command, **kwargs):
            Path(command[-1]).with_suffix(".pdf").write_bytes(b"%PDF-fixture")
            return subprocess.CompletedProcess(command, 0)
        with patch("xtrct_docs.pdf_converter.libreoffice_path", return_value="soffice"), patch(
            "xtrct_docs.pdf_converter._run_converter", side_effect=convert
        ):
            _conversion_slot.acquire()
            try:
                with self.assertRaisesRegex(PdfConversionError, "busy"):
                    docx_to_pdf(b"docx", wait_timeout=0.01, on_stage=stages.append)
            finally:
                _conversion_slot.release()
            self.assertEqual(stages, ["Waiting for PDF conversion\u2026"])
            _conversion_slot.acquire()
            timer = threading.Timer(0.05, _conversion_slot.release)
            timer.start()
            try:
                timings = {}
                docx_to_pdf(b"docx", on_stage=stages.append, timings=timings)
                self.assertGreater(timings["wait"], 0)
                self.assertEqual(stages[-1], "Creating your PDF\u2026")
            finally:
                timer.join()

    def test_actual_hanging_process_is_stopped(self):
        real_popen = subprocess.Popen
        processes = []
        def record(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            processes.append(process)
            return process
        with patch("xtrct_docs.pdf_converter.subprocess.Popen", side_effect=record):
            with self.assertRaises(subprocess.TimeoutExpired):
                _run_converter([sys.executable, "-c", "import time; time.sleep(60)"], timeout=0.2)
        self.assertIsNotNone(processes[0].poll())
        self.assertEqual(_run_converter([sys.executable, "-c", "print('recovered')"], timeout=5).returncode, 0)

    @patch("utils.worksheet_ui.render_page", return_value=Image.new("RGB", (10, 10), "white"))
    def test_add_remove_sections_and_limit_ui(self, renderer):
        app = AppTest.from_string("from utils.worksheet_ui import render_accelerated_worksheet\nrender_accelerated_worksheet()")
        with patch("utils.worksheet_ui.libreoffice_path", return_value="soffice"), patch(
            "utils.worksheet_ui.docx_to_pdf", return_value=b"fixture"
        ), patch("utils.worksheet_ui.page_summary", return_value={"total": 3, "questions": 2, "answers": 1}):
            app.run()
            app.button(key=PREFIX + "add").click().run()
            app.selectbox(key=PREFIX + "section_1_kind").select("No Time").run()
            app.button(key=PREFIX + "generate").click().run()
            self.assertEqual(len(app.session_state[PREFIX + "result"]["sections"]), 2)
            app.number_input(key=PREFIX + "count").set_value(30).run()
            self.assertTrue(app.button(key=PREFIX + "generate").disabled)
            self.assertFalse(app.get("download_button"))
            app.button(key=PREFIX + "remove_1").click().run()
            self.assertFalse(app.button(key=PREFIX + "generate").disabled)
            self.assertFalse(app.exception)

    def test_windows_install_discovery_without_path(self):
        with patch("xtrct_docs.pdf_converter.shutil.which", return_value=None), patch(
            "xtrct_docs.pdf_converter.sys.platform", "win32"
        ), patch("xtrct_docs.pdf_converter.Path.is_file", return_value=True):
            self.assertTrue(libreoffice_path().endswith("soffice.com"))

    def test_content_and_answer_option(self):
        for answers in (True, False):
            data = build_worksheet("No Time", "Hard", "mixed", 5, "Standard", answers)
            document = Document(io.BytesIO(data))
            self.assertEqual(len(document.tables), 5)
            self.assertEqual(any("Answer Key" in p.text for p in document.paragraphs), answers)
            if answers:
                self.assertEqual(document.sections[-1].start_type, 2)  # NEW_PAGE, not ODD_PAGE
        with self.assertRaises(ValueError):
            build_worksheet("Mixed", "Medium", "mixed", 31, "Standard", True)

    def test_conversion_failure_and_cleanup(self):
        with patch("xtrct_docs.pdf_converter.libreoffice_path", return_value=None):
            with self.assertRaises(PdfConversionError):
                docx_to_pdf(b"docx")
        directories = []
        def convert(command, **kwargs):
            source = Path(command[-1])
            directories.append(source.parent)
            self.assertEqual(source.read_bytes(), b"docx")
            source.with_suffix(".pdf").write_bytes(b"%PDF-1.7\nfixture")
            return subprocess.CompletedProcess(command, 0)
        with patch("xtrct_docs.pdf_converter.libreoffice_path", return_value="soffice"):
            with patch("xtrct_docs.pdf_converter._run_converter", return_value=subprocess.CompletedProcess([], 1)):
                with self.assertRaisesRegex(PdfConversionError, "failed"):
                    docx_to_pdf(b"docx")
            with patch("xtrct_docs.pdf_converter._run_converter", side_effect=subprocess.TimeoutExpired("soffice", 1)):
                with self.assertRaises(PdfConversionError):
                    docx_to_pdf(b"docx")
            with patch("xtrct_docs.pdf_converter._run_converter", side_effect=convert):
                self.assertTrue(docx_to_pdf(b"docx").startswith(b"%PDF-"))
                docx_to_pdf(b"docx")
        self.assertNotEqual(*directories)
        self.assertTrue(all(not path.exists() for path in directories))

    @patch("utils.worksheet_ui.render_page", return_value=Image.new("RGB", (10, 10), "white"))
    def test_page_state_and_retry(self, preview_renderer):
        app = AppTest.from_file(str(ROOT / "Home.py"), default_timeout=30)
        with patch("utils.worksheet_ui.libreoffice_path", return_value="soffice"), patch(
            "utils.worksheet_ui.docx_to_pdf", side_effect=PdfConversionError("Please retry")
        ):
            app.run()
            app.session_state["router_section"] = "Kinematics"
            app.session_state["router_activity"] = "Create a worksheet"
            app.run()
            self.assertFalse(app.exception)
            app.button(key=PREFIX + "generate").click().run()
            result = app.session_state[PREFIX + "result"]
            original = result["docx"]
            self.assertEqual(result["error"], "Please retry")
            self.assertFalse(app.get("download_button"))
        with patch("utils.worksheet_ui.libreoffice_path", return_value="soffice"), patch(
            "utils.worksheet_ui.docx_to_pdf", return_value=b"%PDF-fixture"
        ) as converter, patch("utils.worksheet_ui.page_summary", return_value={"total": 2, "questions": 1, "answers": 1}):
            app.button(key=PREFIX + "retry").click().run()
            converter.assert_called_once()
            self.assertEqual(converter.call_args.args, (original,))
            app.run()
            self.assertEqual(len(app.get("download_button")), 1)
            self.assertEqual(app.get("download_button")[0].label, "Download worksheet")
            self.assertTrue(app.checkbox(key=PREFIX + "preview").value)
            preview_renderer.assert_called_once()
            self.assertEqual(app.session_state[PREFIX + "result"]["docx"], original)
            app.selectbox(key=PREFIX + "kind").select("No Time").run()
            options = app.selectbox(key=PREFIX + "target").options
            self.assertGreater(len(options), 1)
            self.assertTrue(any("Settings changed" in item.value for item in app.info))
            self.assertFalse(app.get("download_button"))
            self.assertFalse(app.exception)

    def test_no_renderer_disables_generation(self):
        app = AppTest.from_string("from utils.worksheet_ui import render_accelerated_worksheet\nrender_accelerated_worksheet()")
        with patch("utils.worksheet_ui.libreoffice_path", return_value=None):
            app.run()
            self.assertTrue(app.button(key=PREFIX + "generate").disabled)
            self.assertFalse(app.exception)
            self.assertFalse(app.get("download_button"))

    @patch("utils.worksheet_ui.render_page", return_value=Image.new("RGB", (10, 10), "white"))
    def test_layout_keeps_questions(self, preview_renderer):
        app = AppTest.from_string("from utils.worksheet_ui import render_accelerated_worksheet\nrender_accelerated_worksheet()")
        with patch("utils.worksheet_ui.libreoffice_path", return_value="soffice"), patch(
            "utils.worksheet_ui.docx_to_pdf", return_value=b"fixture"
        ), patch("utils.worksheet_ui.page_summary", return_value={"total": 2, "questions": 1, "answers": 1}):
            app.run()
            app.button(key=PREFIX + "generate").click().run()
            original = app.session_state[PREFIX + "result"]["sections"]
            app.selectbox(key=PREFIX + "spacing").select("Extra writing space").run()
            self.assertEqual(app.button(key=PREFIX + "generate").label, "Update layout")
            app.button(key=PREFIX + "generate").click().run()
            self.assertEqual(app.session_state[PREFIX + "result"]["sections"], original)
            self.assertFalse(app.checkbox(key=PREFIX + "answer_boxes").value)
            app.checkbox(key=PREFIX + "answer_boxes").check().run()
            self.assertEqual(app.button(key=PREFIX + "generate").label, "Update layout")
            app.button(key=PREFIX + "generate").click().run()
            self.assertEqual(app.session_state[PREFIX + "result"]["sections"], original)
            self.assertFalse(app.exception)

    @unittest.skipUnless(libreoffice_path(), "LibreOffice not installed")
    def test_author_pdf_titles(self):
        from contextlib import closing
        import pypdfium2 as pdfium
        sections = generate_sections([("No Acceleration", "Hard", "mixed", 1)])
        data = render_document(sections, "Standard", True, custom_title="Quiz Four", headings=("Moving Carts",))
        with closing(pdfium.PdfDocument(docx_to_pdf(data))) as pdf:
            for index in (0, 1):
                with closing(pdf[index]) as page, closing(page.get_textpage()) as text:
                    content = text.get_text_bounded()
                    if index == 0:
                        self.assertIn("Quiz Four", content)
                        self.assertNotIn("Quiz Four 1", content)
                        self.assertRegex(content, r"Name:[ \t]*_{10,}[ \t]*Date:[ \t]*_{6,}")
                    self.assertIn("Section 1: Moving Carts", content)

    @unittest.skipUnless(libreoffice_path(), "LibreOffice not installed")
    def test_real_pdf(self):
        data = build_worksheet("No Acceleration", "Hard", "mixed", 5, "Standard", True)
        pdf = docx_to_pdf(data)
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertGreater(len(pdf), 1000)
        summary = page_summary(pdf)
        self.assertEqual(summary["answers"], 1)
        self.assertGreater(summary["questions"], 0)
        self.assertTrue(render_page(pdf, 0).startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
