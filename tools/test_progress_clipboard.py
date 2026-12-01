"""Plain TSV remains portable across themes, spreadsheet apps and later tools."""
import csv
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.progress_clipboard import table_tsv


class ClipboardTests(unittest.TestCase):
    def test_round_trip_headers_values_and_persistent_code(self):
        rows = [{"Date/time": "2026-12-01T10:30:00-05:00", "Unit": "Kinematics",
                 "Activity": 'Graphs\tand "motion"\nreview', "Problem type": "Type 1",
                 "Checks": 4, "Correct": 3, "Incorrect": 1, "Stars": 3}]
        text = table_tsv(rows, "0012-3456-7890-1234")
        restored = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
        self.assertEqual(list(restored[0])[:3], ["Date/time", "Unit", "Activity"])
        self.assertEqual(restored[0]["Activity"], rows[0]["Activity"])
        self.assertEqual(restored[0]["Session code"], "0012-3456-7890-1234")
        self.assertEqual(restored[0]["Correct"], "3")
        self.assertNotIn("<table", text)
        self.assertNotIn("style=", text)

    def test_browser_labels_do_not_become_spreadsheet_formulas(self):
        for label in ["=1+1", "+1+1", "-1+1", "@SUM(A1)", "  =1+1"]:
            text = table_tsv([{"Activity": label}], "0012-3456-7890-1234")
            restored = next(csv.DictReader(io.StringIO(text), delimiter="\t"))
            self.assertTrue(restored["Activity"].startswith("'"))


if __name__ == "__main__":
    unittest.main()
