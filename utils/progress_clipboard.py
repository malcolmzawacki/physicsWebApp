"""Copy summary data as plain TSV, without colors, HTML, or theme styling."""
import csv
import io
from pathlib import Path

import streamlit.components.v1 as components

_clipboard = components.declare_component(
    "progress_clipboard", path=str(Path(__file__).with_name("progress_clipboard_frontend")))

SUMMARY_COLUMNS = ("Date/time", "Unit", "Activity", "Problem type", "Checks", "Correct", "Incorrect", "Stars")


def table_tsv(rows, code):
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow([*SUMMARY_COLUMNS, "Session code"])
    for row in rows:
        cells = [str(row.get(column, "")) for column in SUMMARY_COLUMNS] + [code]
        # Browser-restored labels must remain text when pasted into spreadsheets.
        cells = ["'" + cell if cell.lstrip().startswith(("=", "+", "-", "@")) else cell for cell in cells]
        writer.writerow(cells)
    return output.getvalue()


def render_copy_table(rows, code):
    _clipboard(text=table_tsv(rows, code), key="progress_copy_table", default=None)
