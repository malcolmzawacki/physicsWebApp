"""Planning and worksheet reading support for matching forces to possible motions."""

_MOTION_CLUES = {
    "Written descriptions": "Direction and speed changes",
    "Dot diagrams": "Dot order and gap changes",
    "Position–time graphs": "How the slope changes",
    "Velocity–time graphs": "Sign of the slope",
    "Mixed graph types": "Vertical axis and slope",
}

_SIMPLE_QUESTIONS = {
    "cart_balance": "A cart stays on a level, frictionless track. Ignore air resistance.",
    "cart_right": (
        "A cart stays on a level, frictionless track. A steady push acts to the right. Ignore air resistance."
    ),
    "cart_left": (
        "A cart stays on a level, frictionless track. A steady push acts to the left. Ignore air resistance."
    ),
    "load_balance": (
        "A winch pulls a load with a taut vertical cable. The tension equals the load's weight. "
        "It stays clear of the floor and ceiling."
    ),
    "load_up": (
        "A winch pulls a load with a taut vertical cable. The tension is greater than the load's weight. "
        "It stays clear of the floor and ceiling."
    ),
    "load_down": (
        "A winch pulls a load with a taut vertical cable. The tension is less than the load's weight. "
        "It stays clear of the floor and ceiling."
    ),
    "ball_gravity": (
        "A ball near Earth has left the hand. It stays above the ground the whole time. Ignore air resistance."
    ),
}


def organizer_groups(display):
    """Provide one row for comparing the given forces with the motion choices."""
    return [("Compare forces and motion", [
        "Net force direction or zero",
        _MOTION_CLUES[display],
        "Acceleration by choice",
    ])]


def prepare_section(section, kind):
    _, display = kind.split(" / ")
    directions = (
        "Select all motions that fit the forces shown. Compare arrow lengths on the same axis. "
        "The forces stay constant during each motion. The initial velocity is unknown."
    )
    simple_directions = (
        "Choose all motions that fit. Compare arrow lengths on the same axis. "
        "The forces stay the same. The starting velocity is unknown."
    )
    if display == "Dot diagrams":
        directions += " Read the dots in numbered order. They mark equal time intervals. Compare gaps within each choice."
        simple_directions += " Follow the dot numbers. Times between dots are equal. Compare gaps in each choice."
    elif display != "Written descriptions":
        directions += (
            " Right and up are positive. All graphs use schematic units and cover times 0 to 3."
        )
        simple_directions += " Right and up are positive. Time runs from 0 to 3 in schematic units."
        if display != "Velocity–time graphs":
            directions += " Position is measured from the starting point."
            simple_directions += " Measure position from the start."
        if display == "Mixed graph types":
            directions += " Check whether the vertical axis shows position or velocity."
            simple_directions += " Check each vertical axis for position or velocity."
    section["section_instructions"] = directions
    section["simple_instructions"] = simple_directions
    section["emphasis_terms"] = [
        "select all", "choose all", "same axis", "stay constant", "stay the same",
        "initial velocity is unknown", "starting velocity is unknown", "numbered order", "dot numbers",
        "equal time intervals", "times between dots are equal", "right and up are positive", "vertical axis",
    ]
    for problem in section["problems"]:
        case_id = problem["worksheet_case"]["case_id"]
        problem["worksheet_organizer"] = organizer_groups(display)
        problem["simple_question"] = _SIMPLE_QUESTIONS[case_id]
        problem["emphasis_terms"] = [
            "frictionless track", "air resistance", "steady push", "steady horizontal push",
            "to the right", "to the left", "vertical cable", "constant tension",
            "equal to its weight", "greater than its weight", "smaller than its weight",
            "equals the load's weight", "greater than the load's weight", "less than the load's weight",
            "clear of the floor and ceiling", "after leaving the hand", "has left the hand", "above the ground",
        ]
