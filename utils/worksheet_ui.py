"""Bounded pilot for student worksheets, independent of practice state."""
import io
import logging
import time

import streamlit as st

from utils.generators.kinematics.linear_motion_generator import LinearMotionGenerator
from utils.generators.kinematics.const_motion_generator import ConstantMotionGenerator
from utils.generators.kinematics.dist_disp_generator import DistDispGenerator
from utils.generators.kinematics.projectile_generator import ProjectileGenerator
from utils.generators.kinematics.relative_motion_generator import RelativeMotionGenerator
from utils.generators.force_generator import ForceGenerator
from utils.generators.forces.center_of_mass_generator import CenterOfMassGenerator
from utils.generators.forces.tension_generator import TensionGenerator
from utils.generators.forces.atwood_generator import AtwoodGenerator
from utils.generators.forces.incline_generator import InclineGenerator
from utils.generators.forces.centripetal_force_generator import CentripetalForceGenerator
from utils.generators.momentum_generators.collision_generator import CollisionGenerator
from utils.generators.momentum_generators.impulse_generator import ImpulseGenerator
from utils.generators.momentum_generators.momentum import MomentumGenerator
from utils.solve_for import MIXED, target_options
from utils.problem_payload import payload_from_dict
from utils.worksheet_author import unlocked
from xtrct_docs.document_creator import create_doc
from xtrct_docs.payload_adapter import DocumentGenerator
from xtrct_docs.pdf_converter import PdfConversionError, docx_to_pdf, libreoffice_path
from xtrct_docs.pdf_preview import page_summary, render_page
from xtrct_docs.motion_graph_adapter import WorksheetMotionGraphs
from xtrct_docs.matching_graph_adapter import WorksheetMatchingGraphs
from xtrct_docs.momentum_activity_adapter import (
    WorksheetCollisionComparisons, WorksheetForceTimeGraphs, WorksheetImpulseTable,
    WorksheetMomentumComparisons, WorksheetStickingLedger, prepare_momentum_section,
)
from xtrct_docs.mechanics_adapter import prepare_mechanics_section
from xtrct_docs.print_organizer import organizer_kind

from xtrct_docs.dynamics_activity_adapter import (
    WorksheetRecognizingForces, WorksheetForceDiagramMatch, WorksheetForceDiagramBuilder,
    WorksheetForceMotion, WorksheetForceChange, WorksheetForceRanking,
)

PREFIX = "kinematics_worksheet_"
ACTIVITIES = {"Accelerated Motion": LinearMotionGenerator, "Constant Motion": ConstantMotionGenerator,
              "Distance & Displacement": DistDispGenerator, "Projectiles": ProjectileGenerator,
              "Relative Motion": RelativeMotionGenerator, "Types of Motion Graphs": WorksheetMotionGraphs,
              "Matching Motion Graphs": WorksheetMatchingGraphs}
KINEMATICS_ACTIVITIES = tuple(ACTIVITIES)
FORCES_ACTIVITIES = {
    "Newton's Second Law": ForceGenerator, "Center of Mass": CenterOfMassGenerator,
    "Tension": TensionGenerator, "Atwood Machines": AtwoodGenerator,
    "Inclined Planes": InclineGenerator,
    "Centripetal Force": CentripetalForceGenerator,
}
NUMERICAL_FORCES = set(FORCES_ACTIVITIES)
CONCEPTUAL_FORCES = {
    "Recognizing Forces": WorksheetRecognizingForces,
    "Match the Free-Body Diagram": WorksheetForceDiagramMatch,
    "Free-Body Diagram Builder": WorksheetForceDiagramBuilder,
    "Force and Motion Matching": WorksheetForceMotion,
    "Change of State": WorksheetForceChange,
    "Net Force and Acceleration Ranking": WorksheetForceRanking,
}
FORCES_ACTIVITIES = {**CONCEPTUAL_FORCES, **FORCES_ACTIVITIES}
ACTIVITIES.update(FORCES_ACTIVITIES)
MOMENTUM_ACTIVITIES = {
    "Momentum Comparisons": WorksheetMomentumComparisons,
    "Collision Comparisons": WorksheetCollisionComparisons,
    "Impulse and Momentum Change Table": WorksheetImpulseTable,
    "Hit and Stick Momentum Ledger": WorksheetStickingLedger,
    "Impulse from Force-Time Graphs": WorksheetForceTimeGraphs,
    "Momentum": MomentumGenerator, "Impulse": ImpulseGenerator, "Collisions": CollisionGenerator,
}
ACTIVITIES.update(MOMENTUM_ACTIVITIES)
UNIT_ACTIVITIES = {"Kinematics": KINEMATICS_ACTIVITIES, "Forces": tuple(FORCES_ACTIVITIES),
                   "Momentum": tuple(MOMENTUM_ACTIVITIES)}
ACTIVITY_LEVELS = {name: "advanced" for name in ("Relative Motion", "Center of Mass", "Tension", "Atwood Machines", "Inclined Planes", "Centripetal Force")}
WORKSHEET_DIFFICULTIES = {"Momentum": ("Easy",), "Collisions": ("Easy",),
                          "Atwood Machines": ("Medium",), "Inclined Planes": ("Medium",)}


def activity_difficulties(activity):
    if fixed := getattr(ACTIVITIES[activity], "FIXED_DIFFICULTY", None):
        return (fixed,)
    return WORKSHEET_DIFFICULTIES.get(activity, getattr(ACTIVITIES[activity], "DIFFICULTIES", ("Easy", "Medium", "Hard")))


# These prompts include all givens in text; diagrams remain available in practice.
TEXT_ONLY_ADAPTERS = {"Distance & Displacement", "Relative Motion", "Center of Mass", "Tension", "Atwood Machines"}


def available_activities(unit="Kinematics"):
    return [name for name in UNIT_ACTIVITIES[unit]
            if ACTIVITY_LEVELS.get(name, "high") == "high" or st.session_state.get("nav_level", "high") == "advanced"]
MAX_QUESTIONS = 30
SPACING = {"None": 0, "Compact": 0.25, "Standard": 0.5, "Extra writing space": 1.0}
SPACE_LABELS = {"None": "None", "Compact": "Small (¼ inch)",
                "Standard": "Medium (½ inch)", "Extra writing space": "Large (1 inch)"}
INHERIT = "Use document setting"


def _set_preview_page(page, prefix=PREFIX):
    result = st.session_state.get(prefix + "result")
    if result:
        result["selected_page"] = page


def generate_sections(requests):
    requests = [("Accelerated Motion", *r) if len(r) == 4 else r for r in requests]
    requests = [(activity, kind, getattr(ACTIVITIES.get(activity), "FIXED_DIFFICULTY", difficulty), target, count)
                for activity, kind, difficulty, target, count in requests]
    if not requests or len(requests) > MAX_QUESTIONS:
        raise ValueError(f"Choose between 1 and {MAX_QUESTIONS} sections")
    total = 0
    for activity, kind, difficulty, target, count in requests:
        if activity not in ACTIVITIES:
            raise ValueError("Unsupported worksheet activity")
        generator = ACTIVITIES[activity]()
        if kind not in generator.get_problem_types() or difficulty not in activity_difficulties(activity):
            raise ValueError("Unsupported worksheet topic or difficulty")
        if type(count) is not int or not 1 <= count <= MAX_QUESTIONS:
            raise ValueError("Unsupported question count")
        if target not in [MIXED] + [o["id"] for o in target_options(generator, kind, difficulty)]:
            raise ValueError("Unsupported worksheet target")
        total += count
    if total > MAX_QUESTIONS:
        raise ValueError(f"Choose no more than {MAX_QUESTIONS} questions across all sections")
    sections = []
    generators = {}
    for activity, kind, difficulty, target, count in requests:
        if activity not in ACTIVITIES:
            raise ValueError("Unsupported worksheet activity")
        generator = ACTIVITIES[activity]()
        if activity not in generators:
            generators[activity] = generator
        generator = generators[activity]
        labels = {o["id"]: o["label"] for o in target_options(generator, kind, difficulty)}
        heading = activity if activity == kind else f"{activity}: {kind}"
        if not (getattr(generator, "FIXED_DIFFICULTY", None)
                or getattr(generator, "WORKSHEET_NOTE", None) or difficulty == "Standard"):
            heading += f" - {difficulty}"
        if target != MIXED:
            heading += f" - {labels[target]}"
        generated = DocumentGenerator(generator).section(heading, kind, difficulty, target, count=count, gap=0)()
        for section in generated:
            if activity in MOMENTUM_ACTIVITIES:
                prepare_momentum_section(section, activity, kind, difficulty)
            else:
                prepare_mechanics_section(section, activity, kind)
        if activity in TEXT_ONLY_ADAPTERS:
            for section in generated:
                for problem in section["problems"]:
                    if activity == "Tension":
                        problem["optional_tension_diagram"] = problem["diagram_data"]
                        problem["question"] = problem.pop("worksheet_question")
                    if activity == "Atwood Machines":
                        problem["optional_atwood_diagram"] = problem.pop("worksheet_diagram_data")
                    problem["diagram_data"] = None
                    problem.pop("diagram_renderer", None)
        sections.extend(generated)
    return sections


def render_document(sections, spacing, answers, title="Kinematics Practice", diagrams=False, answer_boxes=False,
                    section_layouts=None, *, custom_title="", headings=(), simple_text=False, bold_info=False):
    if spacing not in SPACING or not 1 <= sum(len(s["problems"]) for s in sections) <= MAX_QUESTIONS:
        raise ValueError("Unsupported worksheet length or spacing")
    if section_layouts is not None and len(section_layouts) != len(sections):
        raise ValueError("Each section needs its own layout settings")
    layouts = section_layouts or [(spacing, diagrams, answer_boxes)] * len(sections)
    if any(layout[0] not in SPACING for layout in layouts):
        raise ValueError("Unsupported section spacing")
    sections = [{**section, "heading": (headings[i] if headings else "") or section["heading"],
                           "writing_space_inches": SPACING[layout[0]], "answer_boxes": layout[2],
                           "organizing_help": bool(layout[3]) if len(layout) > 3 else False,
                           "compact_answer_boxes": True}
                for i, (section, layout) in enumerate(zip(sections, layouts))]
    # Render-time copies preserve both answers and diagram specs when toggling layout.
    from xtrct_docs.tension_diagram import tension_inset
    from xtrct_docs.atwood_diagram import atwood_inset
    sections = [{**section, "problems": [dict(problem) for problem in section["problems"]]} for section in sections]
    for section, layout in zip(sections, layouts):
        if layout[1]:
            for problem in section["problems"]:
                if problem.get("optional_tension_diagram"):
                    problem.update(diagram_data=problem["optional_tension_diagram"],
                                   diagram_renderer=tension_inset, inset_diagram=True)
                if problem.get("optional_atwood_diagram"):
                    problem.update(diagram_data=problem["optional_atwood_diagram"],
                                   diagram_renderer=atwood_inset, inset_diagram=True)
    output = io.BytesIO()
    create_doc(custom_title or title, lambda: sections, 1, output_path=output, tables=answer_boxes,
               number_versions=not custom_title, simple_text=simple_text, bold_info=bold_info,
               open_document=False, include_answer_key=answers, answer_key_new_page=True)
    return output.getvalue()


def build_worksheet(problem_type, difficulty, target, count, spacing, answers, *, sections=None):
    sections = generate_sections([(problem_type, difficulty, target, count)]) if sections is None else sections
    return render_document(sections, spacing, answers)


def _add_section(prefix):
    ids = st.session_state[prefix + "section_ids"]
    if len(ids) < MAX_QUESTIONS:
        next_id = st.session_state.get(prefix + "next_section_id", 1)
        ids.append(next_id)
        st.session_state[prefix + "next_section_id"] = next_id + 1


def _remove_section(prefix, section_id):
    ids = st.session_state[prefix + "section_ids"]
    if len(ids) > 1 and section_id in ids:
        ids.remove(section_id)


def _section_controls(prefix, unit, document_spacing):
    first_row = st.columns(3)
    second_row = st.columns(3)
    activities = available_activities(unit)
    if st.session_state.get(prefix + "activity") not in activities:
        st.session_state[prefix + "activity"] = activities[0]
    activity = first_row[0].selectbox("Activity", activities, key=prefix + "activity")
    generator = ACTIVITIES[activity]()
    kinds = generator.get_problem_types()
    if "Mixed" in kinds:
        kinds = ["Mixed"] + [k for k in kinds if k != "Mixed"]
    if st.session_state.get(prefix + "kind") not in kinds:
        st.session_state[prefix + "kind"] = kinds[0]
    kind = first_row[1].selectbox("Worksheet problem type", kinds, key=prefix + "kind")
    levels = list(activity_difficulties(activity))
    if st.session_state.get(prefix + "difficulty") not in levels:
        st.session_state[prefix + "difficulty"] = levels[min(1, len(levels) - 1)]
    if getattr(generator, "WORKSHEET_NOTE", None):
        difficulty = "Standard"
        st.session_state[prefix + "difficulty"] = difficulty
        first_row[2].caption(generator.WORKSHEET_NOTE)
    elif getattr(generator, "FIXED_DIFFICULTY", None):
        difficulty = generator.FIXED_DIFFICULTY
        st.session_state[prefix + "difficulty"] = difficulty
        first_row[2].caption("All six motion shapes included." if activity == "Types of Motion Graphs"
                             else f"Difficulty: {difficulty}")
    else:
        difficulty = first_row[2].selectbox("Worksheet difficulty", levels, disabled=len(levels) == 1, key=prefix + "difficulty")
    if activity == "Matching Motion Graphs":
        first_row[2].caption("All six motion shapes included.")
    labels = {MIXED: "Mixed practice", **{o["id"]: o["label"] for o in target_options(generator, kind, difficulty)}}
    if st.session_state.get(prefix + "target") not in labels:
        st.session_state[prefix + "target"] = MIXED
    target = second_row[0].selectbox("Worksheet solve for", list(labels), format_func=labels.get,
                          disabled=len(labels) == 1, key=prefix + "target")
    count = second_row[1].number_input("Number of questions", min_value=1, max_value=MAX_QUESTIONS, value=5, key=prefix + "count")
    space_labels = SPACE_LABELS if document_spacing is None else {INHERIT: INHERIT, **SPACE_LABELS}
    if st.session_state.get(prefix + "spacing") not in space_labels:
        st.session_state[prefix + "spacing"] = next(iter(space_labels))
    spacing = second_row[2].selectbox("Writing space", list(space_labels), format_func=space_labels.get,
                                      key=prefix + "spacing",
                                      help="Optional blank space below each question. Choose None for the shortest worksheet; answer boxes and drawing workspaces are separate options.")
    options = st.columns(3)
    boxes = options[0].checkbox("Show labeled boxes for final answers", value=False, key=prefix + "answer_boxes",
                                help="Adds a separate labeled box for each answer in a multipart question.")
    options[0].caption("Helps organize questions with more than one answer.")
    diagrams = False
    if activity in ("Tension", "Atwood Machines"):
        diagrams = options[1].checkbox("Include compact diagrams", key=prefix + "diagrams")
    elif (kind == "Change in Momentum (Multiple Choice)"
          or activity in ("Types of Motion Graphs", "Matching Motion Graphs", "Impulse from Force-Time Graphs", "Centripetal Force")
          or activity in CONCEPTUAL_FORCES and activity != "Recognizing Forces"):
        options[1].caption("Required diagrams included.")
    organizing = options[2].checkbox("Include organizing help", key=prefix + "organizing_help",
                                      help="Prints blank quantity and planning fields. Activities without a dedicated organizer use a general knowns / find / plan grid.")
    if spacing == INHERIT:
        spacing = document_spacing
    return (activity, kind, difficulty, target, count), (spacing, diagrams, boxes, organizing)



def worksheet_shortcut(activity):
    if st.button("Create a worksheet", key="worksheet_shortcut_" + activity):
        unit = next(unit for unit, activities in UNIT_ACTIVITIES.items() if activity in activities)
        st.session_state[unit.lower() + "_worksheet_start_activity"] = activity
        st.session_state.router_section = "Dynamics" if unit == "Forces" else unit
        st.session_state.router_group = None
        st.session_state.router_activity = "Create a worksheet"
        st.rerun()


def render_unit_worksheet(unit):
    """Shared builder with unit-scoped choices and session state; no global unit selector."""
    from config import AUTHOR_MODE
    author = AUTHOR_MODE or unlocked()
    prefix = unit.lower() + "_worksheet_"
    start_activity = st.session_state.pop(prefix + "start_activity", None)
    if start_activity in available_activities(unit):
        # An explicit activity shortcut starts a fresh recipe for that activity.
        for key in list(st.session_state):
            if key.startswith(prefix):
                del st.session_state[key]
        st.session_state[prefix + "activity"] = start_activity
    st.subheader("Create a worksheet")
    with st.container():
        st.caption(f"Build {unit} practice with up to {MAX_QUESTIONS} questions in total. Add sections to combine topics from this unit.")
        section_ids = st.session_state.setdefault(prefix + "section_ids", [0])
        custom_title = ""
        document_spacing = None
        headings = []
        if author:
            custom_title = st.text_input("Worksheet title", placeholder=f"{unit} Practice 1",
                                         key=prefix + "title", max_chars=100).strip()
            document_spacing = st.selectbox("Document writing space", list(SPACE_LABELS),
                                            format_func=SPACE_LABELS.get, key=prefix + "document_spacing",
                                            help="Applies below each question unless a section specifies its own spacing.")
        outline = st.empty()
        requests = []
        layouts = []
        for position, section_id in enumerate(section_ids):
            with st.container(border=True):
                st.markdown(f"**Section {position + 1}**")
                request, layout = _section_controls(
                    prefix if section_id == 0 else prefix + f"section_{section_id}_", unit, document_spacing)
                requests.append(request)
                layouts.append(layout)
                if author:
                    headings.append(st.text_input("Section title", key=prefix + f"heading_{section_id}",
                                                  placeholder="Use the automatic topic heading", max_chars=90).strip())
                else:
                    headings.append("")
                if len(section_ids) > 1:
                    st.button("Remove section", key=prefix + f"remove_{section_id}",
                              on_click=_remove_section, args=(prefix, section_id))
        st.button("Add section", key=prefix + "add", disabled=len(section_ids) >= MAX_QUESTIONS,
                  on_click=_add_section, args=(prefix,))
        requests = tuple(requests)
        count = sum(request[4] for request in requests)
        st.caption(f"{count} / {MAX_QUESTIONS} questions across {len(requests)} section(s)")
        over_limit = count > MAX_QUESTIONS
        if over_limit:
            st.warning(f"Reduce the question counts to {MAX_QUESTIONS} or fewer in total.")
        outline.caption(" · ".join(f"{r[4]} {r[0]} ({r[1]})" for r in requests) + f" — {count}/{MAX_QUESTIONS} questions")
        layouts = tuple(layouts)
        answers = st.checkbox("Include answer key at the end", value=True, key=prefix + "answers")
        simple_text = st.session_state.get("worksheet_simple_text", False)
        bold_info = st.session_state.get("worksheet_bold_info", False)
        settings = (requests, layouts, answers, custom_title, tuple(headings), simple_text, bold_info)
        available = bool(libreoffice_path())
        if not available:
            st.info("PDF conversion needs LibreOffice installed on the computer running this app. If it is installed in a custom location, set LIBREOFFICE_PATH to its executable and restart the app.")
        previous = st.session_state.get(prefix + "result")
        same_questions = bool(previous and previous.get("sections") and previous["settings"][0] == settings[0])
        layout_changed = same_questions and previous["settings"][1:] != settings[1:]
        action = "Update layout" if layout_changed else "Generate worksheet"
        if layout_changed:
            st.caption("Updating the layout keeps your questions and answers unchanged.")
        generate_column, download_column = st.columns(2)
        if generate_column.button(action, key=prefix + "generate", type="primary", disabled=(not available and not author) or over_limit):
            st.session_state.pop(prefix + "result", None)
            if AUTHOR_MODE:
                started = time.perf_counter()
            progress = st.empty()
            progress.info("Preparing your worksheet…")
            with st.spinner("Working…"):
                try:
                    sections = previous["sections"] if layout_changed else generate_sections(requests)
                    document = render_document(sections, "Standard", answers, title=f"{unit} Practice",
                                               section_layouts=layouts, custom_title=custom_title, headings=headings,
                                               simple_text=simple_text, bold_info=bold_info)
                    timings = {"document": time.perf_counter() - started} if AUTHOR_MODE else None
                    result = {"settings": settings, "sections": sections, "docx": document, "pdf": None, "error": None, "timings": timings}
                    st.session_state[prefix + "result"] = result
                    if available:
                        try:
                            result["pdf"] = docx_to_pdf(document, on_stage=progress.info, timings=timings)
                        except PdfConversionError as exc:
                            result["error"] = str(exc)
                except Exception:
                    logging.getLogger(__name__).exception("Worksheet generation failed")
                    st.error("We couldn't create this worksheet. Please try again.")
                finally:
                    progress.empty()
        result = st.session_state.get(prefix + "result")
        if not result:
            return
        if result["settings"] != settings:
            st.info("Settings changed. Update the layout to keep these questions." if layout_changed else
                    "Settings changed. Generate a new worksheet to download these choices.")
            return
        if author and result.get("docx"):
            download_column.download_button(
                "Download Word document", result["docx"], f"{unit.lower()}-practice.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                key=prefix + "docx", on_click="ignore")
        for index, (section, layout) in enumerate(zip(result["sections"], layouts), 1):
            if layout[3]:
                problems = section["problems"]
                general = sum(organizer_kind(payload_from_dict(p).extras) == "general" for p in problems)
                st.caption(f"Section {index} organizing help · {len(problems) - general} customized · {general} general")
        if result["error"]:
            st.warning(result["error"])
            if st.button("Retry PDF conversion", key=prefix + "retry", disabled=not available):
                try:
                    with st.spinner("Preparing PDF…"):
                        progress = st.empty()
                        try:
                            result["pdf"] = docx_to_pdf(result["docx"], on_stage=progress.info, timings=result.get("timings"))
                        finally:
                            progress.empty()
                    result["error"] = None
                    st.rerun()
                except PdfConversionError as exc:
                    result["error"] = str(exc)
                    st.error(str(exc))
        if result["pdf"]:
            download_column.download_button("Download worksheet", result["pdf"], f"{unit.lower()}-practice.pdf", "application/pdf",
                                            key=prefix + "pdf", on_click="ignore", type="primary")
            try:
                if "summary" not in result:
                    with st.spinner("Preparing your preview…"):
                        timings = result.get("timings")
                        if timings is not None:
                            preview_started = time.perf_counter()
                        result["summary"] = page_summary(result["pdf"])
                        result["preview_png"] = render_page(result["pdf"], 0)
                        result["preview_page"] = 0
                        if timings is not None:
                            timings["preview"] = time.perf_counter() - preview_started
                            timings["total"] = sum(timings.values())
                summary = result["summary"]
                st.write(f"**{count} questions · {summary['total']} total pages**")
                st.caption(f"Question pages: {summary['questions']} · Answer-key pages: {summary['answers']}")
                if st.checkbox("Show print preview", value=True, key=prefix + "preview"):
                    last_page = summary["total"] - 1
                    page = max(0, min(result.get("selected_page", 0), last_page))
                    first, previous, indicator, next_page, last = st.columns([1, 1, 2, 1, 1])
                    for column, label, name, destination, disabled in (
                        (first, "⏮", "First page", 0, page == 0),
                        (previous, "◀", "Previous page", page - 1, page == 0),
                        (next_page, "▶", "Next page", page + 1, page == last_page),
                        (last, "⏭", "Last page", last_page, page == last_page),
                    ):
                        column.button(label, key=prefix + name, help=name,
                                      disabled=disabled, width="stretch",
                                      on_click=_set_preview_page, args=(destination, prefix))
                    indicator.markdown(f"**Page {page + 1} of {summary['total']}**")
                    if result.get("preview_page") != page:
                        result["preview_png"] = render_page(result["pdf"], page)
                        result["preview_page"] = page
                    st.image(result["preview_png"], caption=f"Page {page + 1} of the downloadable PDF")
            except Exception:
                logging.getLogger(__name__).exception("PDF preview failed")
                st.info("Preview is unavailable. You can still download the PDF.")

            if AUTHOR_MODE and result.get("timings"):
                st.caption("Timing (seconds): " + " · ".join(f"{name}: {seconds:.2f}" for name, seconds in result["timings"].items()))


def render_kinematics_worksheet():
    render_unit_worksheet("Kinematics")


def render_forces_worksheet():
    render_unit_worksheet("Forces")


def render_momentum_worksheet():
    render_unit_worksheet("Momentum")


# Compatibility for callers of the original pilot entry point.
render_accelerated_worksheet = render_kinematics_worksheet
