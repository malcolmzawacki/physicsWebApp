"""Planning space and worksheet reading support for free-body diagram matching."""
from utils.force_diagram_match import CASE_BY_ID


def organizer_groups():
    """Prompt students to compare the situation with the diagrams."""
    return [("Before choosing a diagram", [
        "What interacts with the target?",
        "Which way does each force point?",
        "How do opposing arrows compare?",
    ])]


def prepare_section(section, kind):
    section["simple_instructions"] = (
        "Choose one diagram for each target. Compare opposing arrows on the same axis. "
        "Exact ratios are optional."
    )
    section["emphasis_terms"] = ["opposing arrows", "same axis"]
    for problem in section["problems"]:
        case = CASE_BY_ID[problem["worksheet_case"]["case_id"]]
        problem["emphasis_terms"] = [
            f"Target: {case.scenario.target}",
            "at rest", "stays at rest", "constant speed", "speeding up",
            "has lost contact", "lets go", "has just released",
            "taut cable", "taut rope", "stretched vertical spring", "stretched horizontal spring",
            "ignore air forces", "ignore air resistance", "include air resistance",
        ]
        problem["worksheet_organizer"] = organizer_groups()
