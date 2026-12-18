"""Reading cues and blank calculation fields for the impulse table."""


def organizer_groups(givens):
    """Choose a short plan from the quantities already in the table."""
    if "Duration (s)" not in givens:
        fields = ["Sign of the impulse", "Duration calculation (s)"]
    elif "Final velocity (m/s)" not in givens:
        fields = ["Signed velocity change (m/s)", "Final velocity calculation (m/s)"]
    else:
        fields = ["Signed velocity change (m/s)", "Average force calculation (N)"]
    return [("Plan the calculation", fields)]


def prepare_section(section, kind):
    """Attach paper directions and a plan alongside the existing table."""
    section["simple_instructions"] = "Fill the blanks. Use seconds for time. Right is positive."
    section["emphasis_terms"] = ["durations in seconds", "seconds for time", "right is positive"]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(problem["board_givens"])
