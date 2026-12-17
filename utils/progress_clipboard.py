"""One spreadsheet-safe TSV row per checked answer on the selected date."""
import csv
from datetime import datetime
import io
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit.components.v1 as components

_clipboard = components.declare_component(
    "progress_clipboard", path=str(Path(__file__).with_name("progress_clipboard_frontend")))

EASTERN = ZoneInfo("America/New_York")
COLUMNS = ("Date", "Started at", "Submitted at", "Elapsed seconds", "Unit", "Activity",
           "Problem type", "Difficulty", "Givens", "Requested", "Your answer",
           "Correct answer", "Result", "Question ID", "Check ID", "Session code")


def _cell(value):
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str, separators=(",", ":"))
    # Keep multiline values in one physical spreadsheet row.
    text = " ".join(str(value).replace("\t", " ").splitlines())
    if re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", text):
        return text
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def table_tsv(history, code):
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(COLUMNS)
    for row in history:
        start = datetime.fromisoformat(row["Started at"]) if row.get("Started at") else None
        end = datetime.fromisoformat(row["Checked at"]) if row.get("Checked at") else None
        # Circuit records nest their givens alongside the prompt.
        question = row.get("Question")
        givens = row.get("Givens", question.get("Givens", "") if isinstance(question, dict) else "")
        requested = row.get("Requested", "")
        fields = {
            "Givens": givens,
            "Requested": "; ".join(map(str, requested)) if isinstance(requested, list) else requested,
            "Started at": start.astimezone(EASTERN).isoformat() if start else "",
            "Submitted at": end.astimezone(EASTERN).isoformat() if end else "",
            "Elapsed seconds": int((end - start).total_seconds()) if start and end and end >= start else "",
            "Check ID": row.get("_record_id", ""),
            "Session code": code,
        }
        # Use raw values in target order, without duplicating labels or story names.
        values = row.get("Answer values")
        for i, column in enumerate(("Your answer", "Correct answer")):
            answer = row.get(column)
            if isinstance(values, (list, tuple)) and len(values) == 2 and isinstance(values[i], (list, tuple)):
                fields[column] = values[i][0] if len(values[i]) == 1 else values[i]
            elif isinstance(answer, dict) and any("?" in key for key in answer):
                # Older boards used full subquestions as review keys.
                fields[column] = list(answer.values())
        writer.writerow(_cell(fields.get(column, row.get(column, ""))) for column in COLUMNS)
    return output.getvalue()


def render_copy_table(history, code):
    _clipboard(text=table_tsv(history, code), key="progress_copy_table", default=None)
