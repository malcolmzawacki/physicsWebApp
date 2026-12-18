"""Summarize supports separately from the human review ledger."""
from collections import defaultdict
import random

from utils.problem_payload import payload_from_dict
from utils.solve_for import MIXED, target_options
from utils.worksheet_ui import ACTIVITIES, UNIT_ACTIVITIES, activity_difficulties, generate_sections
from xtrct_docs.print_organizer import organizer_kind


def question_support(name, problem, section):
    p = payload_from_dict(problem).extras
    organizer = {"worksheet_organizer": "Custom plan", "setup": "Custom fields", "force_plan": "Custom steps",
                 "projectile_plan": "Custom axes", "energy_plan": "Custom stages",
                 "general": "General"}[organizer_kind(p)]
    if p.get("simple_question"):
        simple = "Yes"
    elif any(part.get("simple_prompt") for part in p.get("worksheet_parts", [])):
        simple = "Directions and prompts" if section.get("simple_instructions") else "Prompts only"
    elif section.get("simple_instructions"):
        simple = "Directions only"
    else:
        simple = "Original"
    if p.get("worksheet_table"):
        bold = "Table values and directions" if section.get("emphasis_terms") else "Table values"
    elif not p.get("auto_emphasis", True):
        bold = "Selected terms" if p.get("emphasis_terms") else "Labels only"
        if section.get("emphasis_terms") and not p.get("emphasis_terms"):
            bold = "Labels and directions"
    elif p.get("emphasis_terms"):
        bold = "Auto + selected"
    elif p.get("suppress_question_text") or name == "Matching Motion Graphs" or section.get("emphasis_terms"):
        bold = "Selected directions" if section.get("emphasis_terms") else "Directions only"
    else:
        bold = "Auto"
    if any(part["choices"] for part in p.get("worksheet_parts", [])):
        choices = "Indented"
    elif p.get("print_option_columns"):
        choices = "Columns"
    else:
        choices = "—"
    return organizer, simple, bold, choices


def worksheet_support():
    """Exercise the same topics, levels and target choices as the builder."""
    state = random.getstate()
    profiles = {}
    try:
        for unit, names in UNIT_ACTIVITIES.items():
            area = "Dynamics" if unit == "Forces" else unit
            for name in names:
                generator = ACTIVITIES[name]()
                fixed = getattr(generator, "FIXED_DIFFICULTY", None)
                for kind in generator.get_problem_types():
                    for level in ([fixed] if fixed else activity_difficulties(name)):
                        targets = [MIXED] + [t["id"] for t in target_options(generator, kind, level)]
                        observed = set()
                        for target in targets:
                            random.seed(repr((area, name, kind, level, target)))
                            section, = generate_sections([(name, kind, level, target, 2)])
                            for problem in section["problems"]:
                                shared = "Yes" if section.get("section_instructions") else "No"
                                observed.add((*question_support(name, problem, section), shared))
                        columns = tuple(" / ".join(sorted(set(values))) for values in zip(*observed))
                        profiles[area, name, kind, level] = columns
    finally:
        random.setstate(state)
    return profiles


def practice_support(row):
    """Practice features verified in the page handlers, independent of print support."""
    name = row["activity"]
    if name == "Algebra":
        return "Worked steps"
    if name == "Newton's Second Law":
        return "Easy fields, Medium/Hard steps"
    if name == "Constant Motion":
        return "Checked fields for Constant Speed, blank plans for trips"
    if name == "Relative Motion":
        return "Blank plan and hints"
    if name in ("Distance & Displacement", "Types of Motion Graphs", "Matching Motion Graphs",
                "Center of Mass", "Tension", "Atwood Machines", "Inclined Planes", "Centripetal Force"):
        return "Blank plan"
    if name in ("Accelerated Motion", "Momentum", "Types of Energy", "Wave Properties"):
        return "Custom fields"
    if name in ("Projectiles", "Conservation of Energy", "Thermal Energy", "Friction and Distance",
                "Circuit Fundamentals", "Series and Parallel Circuits"):
        return "Custom organizer"
    if name in ("Momentum Comparisons", "Collision Comparisons",
                "Impulse and Momentum Change Table", "Hit and Stick Momentum Ledger",
                "Impulse from Force-Time Graphs"):
        return "Blank plan and hints"
    if name in ("Impulse", "Collisions"):
        return "Blank plan"
    if name in ("Recognizing Forces", "Match the Free-Body Diagram", "Free-Body Diagram Builder",
                "Force and Motion Matching", "Change of State", "Net Force and Acceleration Ranking"):
        return "Blank plan and ranking hints" if name == "Net Force and Acceleration Ranking" else "Blank plan and interaction hints"
    return "Unconfirmed"


def support_table(rows):
    profiles = worksheet_support()
    activities = {row["route"]: row for row in rows if row["activity"] != "Create a worksheet"}
    by_activity = defaultdict(lambda: defaultdict(list))
    for (area, name, kind, level), profile in profiles.items():
        by_activity[area, name][profile].append((kind, level))
    lines = [
        "## Activity supports",
        "",
        f"{len(activities)} activities and tools, including {len(by_activity)} with worksheets. "
        "Only the practice column describes the interactive page. The remaining columns are for worksheets.",
        "",
        "Unconfirmed means practice support still needs checking. A dash means the feature does not apply. "
        "General is the blank planning grid. Custom organizers use question-specific fields or steps. "
        "Original means there is no separate short version.",
        "",
        "Auto enables [term and measurement matching](student_worksheets.md#choosing-what-to-bold) "
        "where the text contains a match. Selected terms are supplied by the activity. "
        "Comparison labels stay bold while their values stay light. The text choices column covers "
        "written options. It excludes graph panels and diagrams.",
        "",
        "The [inventory tool](../tools/activity_support.py) samples two questions per worksheet topic, "
        "difficulty and target, including Mixed. A slash lists multiple observed behaviors. "
        "Sampling does not verify every random case or printed layout. Update the practice mapping when a page changes. "
        "Teacher reviews follow separately below.",
        "",
        "| Activity | Practice support | Worksheet scope | Organizer | Simpler wording | Bold cues | Text choices | Shared directions |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for route, row in activities.items():
        key = (route.split(" / ")[0], row["activity"])
        groups = by_activity.pop(key, {})
        for profile, cases in groups.items() or [(("—",) * 5, [])]:
            scope = "All" if cases else "—"
            if len(groups) > 1:
                kinds = {kind for kind, _ in cases}
                levels = {level for _, level in cases}
                others = [case for other, group in groups.items() if profile != other for case in group]
                if not levels.intersection(level for _, level in others):
                    scope = ", ".join(dict.fromkeys(level for _, level in cases))
                elif not kinds.intersection(kind for kind, _ in others):
                    if row["activity"] == "Force and Motion Matching":
                        displays = {kind.split(" / ")[1] for kind in kinds}
                        if not displays.intersection(kind.split(" / ")[1] for kind, _ in others):
                            kinds = displays
                    scope = ", ".join(sorted(kinds))
                else:
                    scope = ", ".join(f"{kind} ({level})" for kind, level in cases)
            cells = [route, practice_support(row), scope, *profile]
            lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    if by_activity:
        raise ValueError(f"Worksheet activities without a practice mapping: {list(by_activity)}")
    return "\n".join(lines) + "\n\n## Organizing-help review details\n\n"
