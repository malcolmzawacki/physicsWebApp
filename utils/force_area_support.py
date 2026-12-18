"""Reading directions and blank planning fields for force-time graphs."""


def organizer_groups(givens):
    """Use the same blank area plan for one-sided and two-sided graphs."""
    return [
        ("Signed areas", ["Above the time axis (N·s)", "Below the time axis (N·s)"]),
        ("Combine the areas", ["Net impulse calculation", "Reason for momentum change direction"]),
    ]


def prepare_section(section, kind):
    """Preserve the graph and multipart response in both reading versions."""
    section["simple_instructions"] = (
        "Use each graph. Find the signed net impulse. Right is positive. "
        "Circle the direction of momentum change."
    )
    section["emphasis_terms"] = ["signed net impulse", "direction of momentum change", "right is positive"]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(problem["board_givens"])
