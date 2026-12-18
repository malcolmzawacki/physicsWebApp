"""Planning and worksheet reading support for Change of State."""


def organizer_groups():
    """Help students connect the requested motion with each proposed change."""
    return [("Plan the change", [
        "Motion before and after",
        "Net force needed after the change",
        "Push and pull for each choice",
    ])]


def prepare_section(section, kind):
    section["simple_instructions"] = (
        "Level track with no friction. Ignore air resistance. "
        "Change exactly one interaction. Circle all that work."
    )
    section["emphasis_terms"] = ["no friction", "ignore air resistance", "exactly one interaction"]
    for problem in section["problems"]:
        problem["emphasis_terms"] = [
            "no horizontal forces", "adding one interaction", "speeding up",
            "begin moving right", "begin moving left", "constant speed", "slow down",
            "still moving right", "still moving left", "greater rate than before",
        ]
        problem["worksheet_organizer"] = organizer_groups()
