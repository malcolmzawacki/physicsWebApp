"""Browser-only persistence for the existing answer snapshots (no new scores)."""
import json
import math
from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import base64
import uuid

import streamlit as st
import streamlit.components.v1 as components

HISTORY_KEY = "practice_answer_history"
CODE_KEY = "practice_session_code"
STATE_KEY = "_progress_storage_state"
EASTERN = ZoneInfo("America/New_York")


def progress_window(now=None):
    """Return consecutive 5 a.m. Eastern boundaries in browser milliseconds."""
    local = (now or datetime.now(EASTERN)).astimezone(EASTERN)
    start = local.replace(hour=5, minute=0, second=0, microsecond=0, fold=0)
    if local < start:
        start -= timedelta(days=1)
    end = start + timedelta(days=1)
    return {"start": int(start.timestamp() * 1000), "end": int(end.timestamp() * 1000),
            "date": start.date().isoformat()}

_storage = components.declare_component(
    "practice_progress_storage",
    path=str(Path(__file__).with_name("progress_storage_frontend")),
)


def _json_default(value):
    # Existing snapshots can contain NumPy scalars/arrays and tuples.
    if hasattr(value, "tolist"):
        return value.tolist()
    raise TypeError(f"Unsupported progress value: {type(value).__name__}")


def history_for_storage(known_ids=()):
    history = st.session_state.get(HISTORY_KEY, [])
    for row in history:
        if "_record_id" not in row:
            row["_record_id"] = uuid.uuid4().hex
    pending = [row for row in history if row["_record_id"] not in known_ids]
    return json.loads(json.dumps(pending, default=_json_default, allow_nan=False))


def valid_snapshot(snapshot):
    """Treat browser input as untrusted; never execute or unpickle saved data."""
    if not isinstance(snapshot, dict) or snapshot.get("version") != 1:
        return False
    code = snapshot.get("code", "")
    if not isinstance(code, str) or len(code) != 19 or not all(
        len(part) == 4 and part.isascii() and part.isdigit() for part in code.split("-")
    ):
        return False
    if not isinstance(snapshot.get("generation"), str) or not snapshot["generation"]:
        return False
    if type(snapshot.get("expires_at")) not in (int, float) or not math.isfinite(snapshot["expires_at"]):
        return False
    history = snapshot.get("history")
    if not isinstance(history, list):
        return False
    ids = set()
    for row in history:
        if not isinstance(row, dict):
            return False
        record_id = row.get("_record_id")
        if not isinstance(record_id, str) or not record_id or record_id in ids:
            return False
        ids.add(record_id)
        if not isinstance(row.get("Activity"), str) or row.get("Result") not in ("Correct", "Incorrect"):
            return False
        if "Problem type" in row and not isinstance(row["Problem type"], str):
            return False
        if "Unit" in row and not isinstance(row["Unit"], str):
            return False
        if "Question ID" in row and (not isinstance(row["Question ID"], str) or not row["Question ID"]):
            return False
        for field in ("Started at", "Checked at"):
            if field not in row:
                continue
            if not isinstance(row[field], str):
                return False
            try:
                if datetime.fromisoformat(row[field]).tzinfo is None:
                    return False
            except ValueError:
                return False
        if not all(key in row for key in ("Question", "Your answer", "Correct answer")):
            return False
        if not all(isinstance(row.get(key), str) for key in ("Date", "Difficulty", "Explanation")):
            return False
        try:
            date.fromisoformat(row["Date"])
        except ValueError:
            return False
        if not isinstance(row.get("Equations"), list) or not isinstance(row.get("Diagrams"), dict):
            return False
        if not all(isinstance(value, str) for value in row["Equations"]):
            return False
        for label, image in row["Diagrams"].items():
            if not isinstance(label, str) or not isinstance(image, str) or not image.startswith("data:image/png;base64,"):
                return False
            try:
                base64.b64decode(image.split(",", 1)[1], validate=True)
            except ValueError:
                return False
    return True


def accept_snapshot(snapshot):
    """Merge late hydration with new work; a reset generation discards old work."""
    if not valid_snapshot(snapshot):
        return False
    previous = st.session_state.get(STATE_KEY)
    local = history_for_storage()
    pending = local
    if previous and previous["generation"] != snapshot["generation"]:
        pending = []
        # A submission can arrive between the browser's 5 a.m. poll and its
        # response. Keep these new answers, but never undo a same-day clear.
        start = snapshot.get("starts_at")
        if type(start) is int and previous["expires_at"] <= start < snapshot["expires_at"]:
            pending = [row for row in local if row.get("Checked at") and
                       datetime.fromisoformat(row["Checked at"]).timestamp() * 1000 >= start]
    known = {row["_record_id"] for row in snapshot["history"]}
    history = snapshot["history"] + [row for row in pending if row["_record_id"] not in known]
    changed = (history != local or st.session_state.get(CODE_KEY) != snapshot["code"])
    st.session_state[HISTORY_KEY] = history
    st.session_state[CODE_KEY] = snapshot["code"]
    st.session_state[STATE_KEY] = snapshot
    return changed


def accept_storage_event(event):
    """Reconstruct an incremental response using records this session owns.

    Browser storage remains a complete snapshot. Only the wire response is a
    delta; generation changes and initial hydration still replace/merge in full.
    """
    snapshot = event.get("snapshot")
    if not event.get("delta"):
        return accept_snapshot(snapshot)
    previous = st.session_state.get(STATE_KEY)
    if not previous or not valid_snapshot(snapshot) or previous["generation"] != snapshot["generation"]:
        return False
    record_ids = event.get("record_ids")
    if (not isinstance(record_ids, list) or
            any(not isinstance(value, str) or not value for value in record_ids) or
            len(set(record_ids)) != len(record_ids)):
        return False
    known = {row["_record_id"]: row for row in previous["history"]}
    # Newly checked numerical answers may contain NumPy values. Normalize just
    # those pending rows, as the previous full browser response did for us.
    try:
        known.update({row["_record_id"]: row for row in history_for_storage(known)})
    except (TypeError, ValueError):
        return False
    # Existing IDs are immutable. A delayed/cross-tab response cannot replace
    # an answer that is already present in the current server session.
    for row in snapshot["history"]:
        known.setdefault(row["_record_id"], row)
    if any(record_id not in known for record_id in record_ids):
        return False
    complete = {**snapshot, "history": [known[record_id] for record_id in record_ids]}
    return accept_snapshot(complete)


@st.fragment(run_every="30s")
def render_progress_storage():
    """Mounted on every route, after submissions; poll expiry and other tabs too."""
    snapshot = st.session_state.get(STATE_KEY)
    try:
        known_ids = ({row["_record_id"] for row in snapshot["history"]}
                     if snapshot and st.session_state.get("_progress_storage_saved", True) else set())
        history = history_for_storage(known_ids)
    except (TypeError, ValueError):
        st.warning("Progress could not be saved in this browser. This session still works.")
        return
    # Send only new records. In particular, do not retransmit saved diagrams on
    # every polling tick over the school's connection.
    metadata = {key: value for key, value in snapshot.items() if key != "history"} if snapshot else None
    known_record_ids = [row["_record_id"] for row in st.session_state.get(HISTORY_KEY, [])]
    event = _storage(snapshot=metadata, history=history, known_record_ids=known_record_ids,
                     progress_window=progress_window(),
                     key="practice_progress_browser", default=None)
    if isinstance(event, dict) and event.get("snapshot"):
        # Component values persist across reruns. Consume each response only once.
        if event != st.session_state.get("_progress_storage_event"):
            st.session_state["_progress_storage_event"] = event
            st.session_state["_progress_storage_saved"] = event.get("saved", False)
            if accept_storage_event(event):
                st.rerun()
    # Midnight changes the selected default day even on a page left open overnight.
    from utils.session_progress import progress_date
    day = progress_date().isoformat()
    previous_day = st.session_state.get("_progress_storage_day", day)
    st.session_state["_progress_storage_day"] = day
    if previous_day != day:
        st.session_state.pop("progress_day", None)
        st.rerun()
