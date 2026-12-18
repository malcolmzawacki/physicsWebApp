"""Blank observation fields for position–time and velocity–time graph practice."""


def organizer_groups(problem):
    """Ask for observations from the shown graph without using the answer key."""
    kind = problem.get("problem_type")
    if kind == "Position-Time Graph":
        return [("Read the slope", [
            "Slope sign", "Steepness near the start", "Steepness near the end",
        ])]
    if kind == "Velocity-Time Graph":
        return [("Read velocity from the vertical axis", [
            "Velocity sign", "Speed near the start (m/s)", "Speed near the end (m/s)",
        ])]
    return []


def prepare_section(section, kind):
    """Add reading options and use the same organizer fields on paper."""
    section["section_instructions"] = (
        "Use each graph to identify the direction of motion and describe how the speed changes. "
        "Circle one choice in each row."
    )
    section["simple_instructions"] = "For each graph, circle one direction and one motion state."
    section["emphasis_terms"] = ["direction of motion", "speed changes", "direction", "motion state"]
    for problem in section["problems"]:
        problem["suppress_question_text"] = True
        problem["worksheet_organizer"] = organizer_groups({"problem_type": kind})
