"""Check worksheet reading options for all three Momentum targets."""

from copy import deepcopy
from io import BytesIO
import unittest
from unittest.mock import patch

from docx import Document

from utils.generators.momentum_generators.momentum import MomentumGenerator
from xtrct_docs.document_creator import create_doc
from xtrct_docs.momentum_activity_adapter import prepare_momentum_section


class MomentumSupportTests(unittest.TestCase):
    def test_reading_options_preserve_each_target_and_checked_setup(self):
        generator = MomentumGenerator()
        for target, answer, unit, given, phrase in (
            ("momentum", 24, "N·s", ("3 kg", "8 m/s"), "moves at"),
            ("mass", 3, "kg", ("24 N·s", "8 m/s"), "moves at"),
            ("velocity", 8, "m/s", ("24 N·s", "3 kg"), "momentum"),
        ):
            with self.subTest(target=target), patch(
                "utils.generators.momentum_generators.momentum.random_noun", return_value="cart"
            ), patch("utils.generators.momentum_generators.momentum.random.randint", side_effect=(3, 8)):
                problem = generator.momentum_q(target)
                question = problem["question"]
                units = problem["units"][:]
                extras = deepcopy(problem["extras"])
                section = {"heading": "Momentum", "problems": [problem], "gap": 0}
                prepare_momentum_section(section, "Momentum", "Momentum", "Easy")
                self.assertEqual(problem["question"], question)
                self.assertEqual(problem["answers"], [answer])
                self.assertEqual(problem["units"], units)
                self.assertEqual(problem["extras"], extras)
                lines = problem["simple_question"].splitlines()
                self.assertEqual([line.split(" = ")[1].rstrip() for line in lines[:-1]], list(given))
                self.assertEqual(lines[-1], f"Find the {target} ({unit}).")

                for simple in (False, True):
                    for bold in (False, True):
                        file = BytesIO()
                        create_doc("Momentum", lambda: [section], 1, tables=False, include_graphs=False,
                                   output_path=file, open_document=False, include_answer_key=False,
                                   simple_text=simple, bold_info=bold)
                        paragraphs = Document(file).tables[0].cell(0, 0).paragraphs
                        found = {run.text for paragraph in paragraphs for run in paragraph.runs if run.bold}
                        expected = list(given)
                        expected.append(target if simple else phrase)
                        for text in expected:
                            self.assertEqual(text in found, bold, (simple, bold, found))
                        self.assertNotIn("cart", found)


if __name__ == "__main__":
    unittest.main()
