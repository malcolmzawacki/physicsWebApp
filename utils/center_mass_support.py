"""Worksheet reading and planning support for center-of-mass problems."""


def organizer_groups(problem):
    """Return blank fields for the displayed objects and the relevant axes."""
    data = problem.get("diagram_data")
    if not data or not data.get("masses"):
        return []

    labels = ["Mass (kg)", "x position (m)"]
    totals = ["Total mass (kg)", "Sum of mass × x (kg·m)"]
    if "y_list" in data:
        labels.append("y position (m)")
        totals.append("Sum of mass × y (kg·m)")

    objects = [(f"Object {i}", labels.copy()) for i in range(1, len(data["masses"]) + 1)]
    return [*objects, ("Combine the objects", totals)]


def prepare_section(section, kind):
    """Write both reading versions from the same masses and coordinates."""
    two_dimensional = kind == "Two Dimensional"
    task = "Give the x and y coordinates" if two_dimensional else "Give the x coordinate"
    section["section_instructions"] = f"Find the center of mass for each set. {task} in meters."
    for problem in section["problems"]:
        data = problem["diagram_data"]
        positions = (zip(data["x_list"], data["y_list"], strict=True)
                     if two_dimensional else data["x_list"])
        regular, shorter, coordinate_terms = [], [], []
        for i, (mass, position) in enumerate(zip(data["masses"], positions, strict=True), 1):
            if two_dimensional:
                x, y = position
                coordinate = f"({x}, {y}) m"
                coordinate_terms.append(coordinate)
                short_position = f"(x, y) = {coordinate}"
            else:
                coordinate = f"{position} m"
                short_position = f"x = {coordinate}"
            regular.append(f"Object {i} has a mass of {mass} kg and is at {coordinate}.")
            shorter.append(f"Object {i} ({mass} kg) at {short_position}.")

        problem["question"] = " ".join(regular)
        problem["simple_question"] = "  \n".join(shorter)
        problem["emphasis_terms"] = coordinate_terms
        problem["worksheet_organizer"] = organizer_groups(problem)
