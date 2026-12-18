"""Worksheet reading options and a blank planning grid for Relative Motion."""


_CONVENTION = ("Assume all velocities are constant. Use negative velocities for motion "
               "opposite the positive direction.")
_RESULT_UNITS = {"velocity": "m/s", "separation": "m", "meeting": "s"}


def organizer_groups(problem):
    """Label the given quantities, working space, and target without filling cells."""
    case = problem["extras"]["case"]
    labels = [label for label in problem["extras"]["givens"] if label.endswith("(m/s)")]
    groups = [("Given velocities in their named frames", labels)]
    if case["kind"] != "velocity":
        distances_and_times = [label for label in problem["extras"]["givens"] if label not in labels]
        groups.append(("Given distances and times", distances_and_times))
    if case["problem_type"] == "Combined":
        groups.append(("Compare in a common frame", ["Common reference frame",
                       "Person A in that frame (m/s)", "Person B in that frame (m/s)"]))
    elif case["kind"] != "velocity":
        groups.append(("Plan the calculation", ["Velocity of A relative to B (m/s)"]))
    groups.append(("Find", [problem["units"][0]]))
    return groups


def _short_question(problem):
    details = problem["extras"]
    case = details["case"]
    lines = []
    for row in problem["diagram_data"]:
        value = "?" if row["value"] is None else f"{row['value']:+g}"
        lines.append(f"{row['label']}: {value} m/s")
    if case["kind"] != "velocity":
        lines.append(f"Start: B is {case['gap']:g} m to the right of A.")
    if case["kind"] == "separation":
        lines.append(f"After {case['time']:g} s, the objects have not passed each other.")
    if details["solve_for"] != "result":
        lines.append(f"{case['result_label']}: {case['result']:g} {_RESULT_UNITS[case['kind']]}.")
    target = problem["units"][0]
    lines.append(f"Find {target[0].lower()}{target[1:]}.")
    return "  \n".join(lines)


def prepare_section(section, kind):
    """Move invariant context to the section and derive a concise stem from its givens."""
    problems = section["problems"]
    contexts = {p["extras"]["case"]["context"] for p in problems}
    shared_context = next(iter(contexts)) if len(contexts) == 1 else ""
    section["section_instructions"] = " ".join(filter(None, (shared_context, _CONVENTION)))
    for problem in problems:
        context = problem["extras"]["case"]["context"]
        intro = f"{context}\n\n{_CONVENTION}\n\n"
        prefix = f"{context}\n\n" if not shared_context else ""
        stem = problem["question"].removeprefix(intro)
        problem["question"] = prefix + stem.replace("**", "")
        problem["simple_question"] = prefix + _short_question(problem)
        problem["worksheet_organizer"] = organizer_groups(problem)
        # The measurement already stands out in each row. Keep the frame label
        # at normal weight and emphasize the target only where it is requested.
        target = problem["units"][0]
        target_label = target.rsplit(" (", 1)[0]
        problem["emphasis_terms"] = [f"Find: {target_label}", f"Find {target}"]
        if kind == "Independent motion" and problem["extras"]["case"]["kind"] == "separation":
            problem["emphasis_terms"].append("have not passed each other")
