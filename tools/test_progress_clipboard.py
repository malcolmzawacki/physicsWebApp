"""Plain TSV remains portable across themes, spreadsheet apps and later tools."""
import csv
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.progress_clipboard import table_tsv


class ClipboardTests(unittest.TestCase):
    def test_round_trip_headers_values_and_persistent_code(self):
        rows = [{"Started at": "2026-11-01T05:55:00+00:00", "Checked at": "2026-11-01T06:05:00+00:00",
                 "Unit": "Kinematics", "Activity": "Graphs", "Problem type": "Type 1",
                 "Givens": {"v (m/s)": 0, "t (s)": 10}, "Requested": ["Distance (m)", "Speed (m/s)"],
                 "Question": 'Graphs\tand "motion"\nreview', "Your answer": {"A": 1, "B": 2},
                 "Correct answer": {"A": 2, "B": 1}, "Result": "Incorrect",
                 "Question ID": "q1", "_record_id": "check1", "Diagrams": {"A": "image-data"}}]
        text = table_tsv(rows, "0012-3456-7890-1234")
        restored = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
        self.assertEqual(len(text.splitlines()), 2)
        self.assertEqual(restored[0]["Started at"], "2026-11-01T01:55:00-04:00")
        self.assertEqual(restored[0]["Submitted at"], "2026-11-01T01:05:00-05:00")
        self.assertEqual(restored[0]["Elapsed seconds"], "600")
        self.assertNotIn("Question", restored[0])
        self.assertNotIn("Question details", restored[0])
        self.assertNotIn("motion", text)
        self.assertEqual(json.loads(restored[0]["Givens"]), rows[0]["Givens"])
        self.assertEqual(restored[0]["Requested"], "Distance (m); Speed (m/s)")
        self.assertEqual(json.loads(restored[0]["Your answer"]), rows[0]["Your answer"])
        self.assertEqual(restored[0]["Result"], "Incorrect")
        self.assertEqual(restored[0]["Check ID"], "check1")
        self.assertNotIn("image-data", text)
        self.assertEqual(restored[0]["Activity"], rows[0]["Activity"])
        self.assertEqual(restored[0]["Session code"], "0012-3456-7890-1234")
        self.assertNotIn("<table", text)
        self.assertNotIn("style=", text)

    def test_legacy_answers_keep_known_fields_only(self):
        rows = [{"Date": "2026-12-01", "Question": {"Question": "Find current", "Givens": {"R": 5}}},
                {"Checked at": "2026-12-01T15:30:00+00:00"}]
        exported = list(csv.DictReader(io.StringIO(table_tsv(rows, "code")), delimiter="\t"))
        self.assertEqual(exported[0]["Date"], "2026-12-01")
        self.assertEqual(json.loads(exported[0]["Givens"]), {"R": 5})
        self.assertNotIn("Find current", table_tsv(rows, "code"))
        self.assertEqual(exported[0]["Submitted at"], "")
        self.assertEqual(exported[1]["Submitted at"], "2026-12-01T10:30:00-05:00")
        for row in exported:
            self.assertEqual(row["Started at"], "")
            self.assertEqual(row["Elapsed seconds"], "")

    def test_board_answers_do_not_repeat_question_text(self):
        prompt = "What is the direction of cart A’s momentum?"
        row = {"Question": "Rank the carts.", "Question details": {"Choices": ["old option"]},
               "Requested": ["Rank A", "A direction"],
               "Your answer": {"Rank for cart A": 1, prompt: "Right"},
               "Correct answer": {"Rank for cart A": 2, prompt: "Left"}}
        text = table_tsv([row], "code")
        for phrase in (prompt, "Rank the carts", "old option"):
            self.assertNotIn(phrase, text)
        result = next(csv.DictReader(io.StringIO(text), delimiter="\t"))
        self.assertEqual(json.loads(result["Your answer"]), [1, "Right"])
        self.assertEqual(json.loads(result["Correct answer"]), [2, "Left"])

    def test_generator_facts_exclude_the_requested_value(self):
        from utils.generators.momentum_generators.collision_generator import CollisionGenerator
        from utils.generators.momentum_generators.momentum import MomentumGenerator
        from utils.problem_payload import payload_from_dict
        from utils.session_progress import payload_givens
        for kind in ("Elastic Collision", "Inelastic Collision"):
            payload = payload_from_dict(CollisionGenerator().choose_problem_dict(kind, "Easy"))
            givens = payload_givens(payload)
            self.assertEqual("v1 final (m/s)" in givens, kind == "Elastic Collision")
            self.assertNotIn(payload.extras["requested"], givens)
        payload = payload_from_dict(MomentumGenerator().choose_problem_dict("Momentum", "Easy"))
        self.assertEqual(len(payload_givens(payload)), 2)
        self.assertNotIn(payload.units[0], payload_givens(payload))

    def test_browser_labels_do_not_become_spreadsheet_formulas(self):
        for label in ["=1+1", "+1+1", "-1+1", "@SUM(A1)", "  =1+1"]:
            text = table_tsv([{"Activity": label}], "0012-3456-7890-1234")
            restored = next(csv.DictReader(io.StringIO(text), delimiter="\t"))
            self.assertTrue(restored["Activity"].startswith("'"))


if __name__ == "__main__":
    unittest.main()
