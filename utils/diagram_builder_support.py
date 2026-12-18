"""Planning and worksheet reading support for drawing free-body diagrams."""
from utils.force_diagram_match import CASE_BY_ID


_SITUATION_CLUES = (
    "rests on", "stays at rest", "constant speed", "speeding up",
    "nothing pushes or pulls it sideways", "has lost contact", "lets go",
    "after leaving a thrower's hand", "has just released the cart", "touches nothing",
    "rough", "taut cable", "taut rope", "rope is vertical", "touches only the rope",
    "stretched vertical spring", "stretched horizontal spring", "fixed anchor is to the left",
    "ignore air forces", "ignore air resistance", "include air resistance",
)


def organizer_groups():
    return [("Plan the force arrows", [
        "What interacts with the target?",
        "Forces and their directions",
        "Relative arrow lengths on each axis",
    ])]


def prepare_section(section, kind):
    section["simple_instructions"] = (
        "Draw and label each target's force arrows. Compare opposing arrows on each axis. "
        "Exact ratios are optional."
    )
    section["emphasis_terms"] = ["force arrows", "opposing arrows", "each axis", "same axis"]
    for problem in section["problems"]:
        target = CASE_BY_ID[problem["worksheet_case"]["case_id"]].scenario.target
        problem["emphasis_terms"] = [f"Target: {target}", *_SITUATION_CLUES]
        problem["worksheet_organizer"] = organizer_groups()
