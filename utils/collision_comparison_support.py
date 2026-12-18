"""Shared reading cues and blank case calculations for collision comparisons."""


def organizer_groups(givens):
    """Leave space for a force calculation or an explanation in either case."""
    return [
        (f"Case {letter}", [
            "Signed velocity change (m/s)",
            "Momentum change magnitude (kg·m/s)",
            "Average net force reasoning",
        ])
        for letter in givens
    ]


def prepare_section(section, kind):
    """Add directions and a plan without altering the comparison rows."""
    section["simple_instructions"] = (
        "Compare two separate collisions. Right is positive. Circle one answer per part."
    )
    section["emphasis_terms"] = ["separate collisions", "right is positive"]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(problem["board_givens"])
