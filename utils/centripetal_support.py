"""Blank planning fields and shorter worksheet prompts for circular motion."""

from utils.generators.forces.centripetal_force_generator import (
    CONICAL, FLAT_CURVE, GRAVITY, VERTICAL_LOOP, VERTICAL_STRING,
)


_SUBJECTS = {
    VERTICAL_STRING: "A ball on a light string moves in a vertical circle.",
    VERTICAL_LOOP: "A cart moves inside a vertical loop.",
    CONICAL: "A bob on a string moves at constant speed in a horizontal circle.",
    FLAT_CURVE: "A car follows a flat, unbanked curve without sliding.",
}


def _case(problem):
    return problem.get("circular_motion") or problem.get("extras", {}).get("circular_motion")


def organizer_groups(problem):
    """Use the given labels and the physical model to select blank fields."""
    case = _case(problem)
    if not case:
        return []
    kind = problem["problem_type"]
    target = case["target"]
    if kind in (VERTICAL_STRING, VERTICAL_LOOP):
        fields = (["Inward direction at the top", "Force condition at minimum speed"]
                  if target.startswith("minimum speed") else
                  ["Inward direction at this location", "Radial component of weight", "Inward force balance"])
    elif kind == CONICAL:
        fields = ["Vertical force balance"]
        if target != "string tension":
            if "String length" in case["givens"]:
                fields.append("Horizontal path radius")
            fields.append("Inward force balance")
    else:
        fields = ["Inward force balance"]
        if "actual static friction force" not in target:
            fields.extend(["Vertical force balance", "Static friction at the sliding threshold"])
    return [("Given information", list(case["givens"])), ("Plan the calculation", fields)]


def prepare_section(section, kind):
    """Prepare a paper layout using the same givens and requested quantity."""
    gravity = rf"Use $g = {GRAVITY}\ \mathrm{{m/s^2}}$."
    section["section_instructions"] = gravity
    for problem in section["problems"]:
        case = _case(problem)
        target = case["target"]
        problem["question"] = problem["question"].removesuffix(" " + gravity)
        lines = [_SUBJECTS[kind]]
        if kind in (VERTICAL_STRING, VERTICAL_LOOP):
            position = problem["diagram_data"]["position"]
            if not target.startswith("minimum speed"):
                location = "side, level with the center" if position == "side" else position
                lines.append(f"Location in the circle is the {location}.")
        lines.extend(f"{label} = {value}" for label, value in case["givens"].items())
        units = " Give your answer in degrees." if problem["units"][0] == "°" else ""
        lines.append(f"Find the {target}.{units}")
        problem["simple_question"] = "  \n".join(lines)
        problem["worksheet_organizer"] = organizer_groups({**problem, "problem_type": kind})
        problem["emphasis_terms"] = [
            target, "inside a vertical loop", "at the top", "at the bottom",
            "level with the center", "flat, unbanked", "does not slide", "from the vertical",
        ]
        if "Coefficient of static friction" in case["givens"]:
            problem["emphasis_terms"].append(case["givens"]["Coefficient of static friction"])
        # Preserve the geometry beside the prompt and the workspace below it.
        problem.update(inset_diagram=True, inset_doc_width=2.7)
