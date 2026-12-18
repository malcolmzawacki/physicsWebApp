"""Planning fields shared by Distance & Displacement practice and worksheets."""


_DIRECTION_PAIRS = (("right", "left"), ("up", "down"), ("east", "west"), ("north", "south"))


def organizer_groups(problem):
    """Return blank fields for the active axes, including travel in both directions."""
    movements = problem.get("diagram_data")
    if not movements:
        return []
    directions = {direction.lower() for direction, _ in movements}
    axes = [pair for pair in _DIRECTION_PAIRS if directions.intersection(pair)]
    if not axes:
        return []

    if len(axes) == 1:
        labels = [f"Distance traveled {direction} (m)" for direction in axes[0]]
        return [("Group the legs by direction", labels)]

    return [
        (f"{positive.capitalize()}–{negative} axis ({positive} is positive)", [
            f"Distance traveled {positive} (m)",
            f"Distance traveled {negative} (m)",
            "Signed displacement (m)",
        ])
        for positive, negative in axes
    ]


def prepare_section(section, kind):
    """Attach planning fields and direction cues while the movement data are available."""
    for problem in section["problems"]:
        groups = organizer_groups(problem)
        if not groups:
            continue
        problem["worksheet_organizer"] = groups
        problem["emphasis_terms"] = sorted({
            direction.lower() for direction, _ in problem["diagram_data"]
        })
