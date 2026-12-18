"""Reading options and blank planning fields for two-wire equilibrium."""


def organizer_groups(problem):
    """Give students room to copy givens and write signed force expressions."""
    if problem.get("problem_type") != "Suspension":
        return []
    return [
        ("Given information (angles from horizontal)", [
            "Mass (kg)", "Wire 1 angle and direction", "Wire 2 angle and direction",
        ]),
        ("Signed component expressions (right and up are positive)", [
            "Wire 1 horizontal", "Wire 1 vertical",
            "Wire 2 horizontal", "Wire 2 vertical",
        ]),
        ("Balance the forces", [
            "Weight (N)", "Horizontal balance equation", "Vertical balance equation",
        ]),
    ]


def prepare_section(section, kind):
    """Give each wire its own line using the same printed values and directions."""
    for problem in section["problems"]:
        introduction, _, wires = problem["worksheet_question"].partition(" Wire 1: ")
        first_wire, _, second_wire = wires.partition("; wire 2: ")
        problem["simple_question"] = (
            f"{introduction}  \nWire 1: {first_wire}.  \nWire 2: {second_wire}"
        )
        problem["emphasis_terms"] = ["at rest", "up-right", "up-left", "down-right", "down-left"]
        problem["worksheet_organizer"] = organizer_groups({"problem_type": kind})
