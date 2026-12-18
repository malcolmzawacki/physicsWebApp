"""Planning fields and worksheet wording for trips with multiple legs."""


def _quantities(problem):
    return {unit.split(" (", 1)[0].lower() for unit in problem["units"]}


def organizer_groups(problem, *, show_sign_convention=True):
    """Use the leg count and requested quantities to choose blank fields."""
    trip = problem.get("worksheet_trip") or problem.get("extras", {}).get("worksheet_trip")
    if not trip:
        return []

    _, legs = trip
    requested = _quantities(problem)
    directional = "average velocity" in requested
    if directional:
        fields = ["Signed displacement (m)", "Signed velocity (m/s)", "Time (s)"]
    else:
        fields = ["Distance (m)", "Speed (m/s)", "Time (s)"]

    groups = [(f"Leg {number}", fields.copy()) for number in range(1, len(legs) + 1)]
    if directional and show_sign_convention:
        groups[0] = ("Leg 1 (right is positive)", groups[0][1])

    totals = ["Total time (s)"]
    if "average speed" in requested:
        totals.append("Total distance (m)")
    if directional:
        totals.append("Net displacement (m)")
    return [*groups, ("Whole trip", totals)]


def prepare_section(section, kind):
    """Preserve the sampled trip and put its shared targets above the questions."""
    if kind == "Constant Speed":
        return

    problems = section["problems"]
    targets = [unit.split(" (", 1)[0].lower() for unit in problems[0]["units"]]
    task = targets[0] if len(targets) == 1 else ", ".join(targets[:-1]) + " and " + targets[-1]
    directions = f"Find the {task} for each trip."
    if "average velocity" in targets:
        directions += " Take right as positive."
    section["section_instructions"] = directions

    for problem in problems:
        noun, legs = problem["worksheet_trip"]
        phrases = ["at " + leg if " m/s" in leg else leg for leg in legs]
        article = "An" if noun[0].lower() in "aeiou" else "A"
        problem["question"] = f"{article} {noun} travels " + ", then ".join(phrases) + "."
        steps = [f"Leg {number}. {leg}." for number, leg in enumerate(legs, 1)]
        problem["simple_question"] = "  \n".join([f"{article} {noun} makes this trip.", *steps])
        problem["emphasis_terms"] = ["to the left", "to the right"]
        problem["worksheet_organizer"] = organizer_groups(problem, show_sign_convention=False)
