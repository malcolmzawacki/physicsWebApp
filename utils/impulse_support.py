"""Reading and planning support for impulse and change in momentum."""

_MULTIPLE_CHOICE = "Change in Momentum (Multiple Choice)"
_MOMENTUM_CHANGE = "Change in momentum (N·s)"
_VELOCITY_CHANGE = "Change in velocity (m/s)"
_IMPULSE = "Impulse (N·s)"
_INITIAL_MOMENTUM = "Initial momentum (N·s)"
_FINAL_MOMENTUM = "Final momentum (N·s)"
_INITIAL_VELOCITY = "Initial velocity (m/s)"
_FINAL_VELOCITY = "Final velocity (m/s)"
_DIRECTION_TERMS = ("increases by", "decreases by", "speeds up", "slows down")
INITIAL_DIRECTION_CONVENTION = "Take the object's initial direction of motion as positive."
_SIGNED_TARGETS = ("force", "change in velocity", "change in momentum", "initial velocity", "final velocity")


def _quantity_label(label):
    name, unit = label.removesuffix(")").split(" (", 1)
    names = {"Initial p": "Initial momentum", "Final p": "Final momentum",
             "Δp": "Change in momentum", "Δv": "Change in velocity"}
    return f"{names.get(name, name.capitalize())} ({unit.replace('Ns', 'N·s')})"


def organizer_groups(problem):
    """Return empty fields for the displayed quantities and useful intermediate steps."""
    kind = problem.get("problem_type")
    difficulty = problem.get("difficulty")
    diagram = problem.get("diagram_data")
    if diagram and diagram.get("label_type") == "momentum":
        return [("Read the diagram", [_INITIAL_MOMENTUM, _FINAL_MOMENTUM]),
                ("Plan the calculation", [_MOMENTUM_CHANGE])]
    if diagram and diagram.get("label_type") == "velocity":
        plan = [_VELOCITY_CHANGE, _MOMENTUM_CHANGE]
        if difficulty == "Hard":
            plan = [_VELOCITY_CHANGE, _IMPULSE, "Force × time for a choice (N·s)"]
        return [("Read the diagram", ["Mass (kg)", _INITIAL_VELOCITY, _FINAL_VELOCITY]),
                ("Plan the calculation", plan)]

    givens = problem.get("givens") or problem.get("extras", {}).get("givens")
    units = problem.get("units")
    if not givens or not units:
        return []

    target = _quantity_label(units[0])
    known = [_quantity_label(label) for label in givens]
    steps = []
    if kind == "Impulse" and difficulty in ("Medium", "Hard"):
        if difficulty == "Hard":
            steps.append(_VELOCITY_CHANGE)
        steps.append(_IMPULSE)
    elif kind == "Change in Momentum" and difficulty in ("Medium", "Hard"):
        steps.append(_MOMENTUM_CHANGE if target == _VELOCITY_CHANGE else _VELOCITY_CHANGE)
    return [("Given information", known), ("Plan the calculation", [*steps, target])]


def prepare_section(section, kind):
    """Add paper wording and organizers after the shared Momentum adapter."""
    if kind == _MULTIPLE_CHOICE:
        hard = section["problems"][0]["difficulty"] == "Hard"
        if hard:
            section["section_instructions"] = (
                "Use each diagram to find the impulse. Circle the force and time that produce it. Right is positive."
            )
            section["simple_instructions"] = "Circle the force and time for each impulse. Right is positive."
        else:
            section["section_instructions"] = (
                "Use each diagram to find the signed change in momentum. Circle one answer. Right is positive."
            )
            section["simple_instructions"] = "Circle each signed momentum change. Right is positive."
    else:
        conventions = {p.get("extras", {}).get("impulse_sign_convention") for p in section["problems"]}
        if conventions == {INITIAL_DIRECTION_CONVENTION}:
            section["section_instructions"] = INITIAL_DIRECTION_CONVENTION
            section["simple_instructions"] = "The object's initial direction is positive."
    for problem in section["problems"]:
        if kind == _MULTIPLE_CHOICE:
            problem["emphasis_terms"] = ["force and time"] if hard else ["change in momentum"]
        else:
            extras = problem.get("extras", {})
            noun = extras.get("impulse_object")
            convention = extras.get("impulse_sign_convention")
            if noun:
                problem["simple_question"] = f"Object = {noun}  \n{problem['simple_question']}"
            if convention and conventions == {convention}:
                problem["question"] = problem["question"].removesuffix(f" {convention}")
            elif convention:
                problem["simple_question"] += f"  \n{convention}"
            target = problem["units"][0].split(" (", 1)[0].lower()
            if target in _SIGNED_TARGETS and (convention or target == "change in momentum"):
                problem["simple_question"] = problem["simple_question"].replace(
                    f"Find the {target}", f"Find the signed {target}")
            problem["emphasis_terms"] = [*_DIRECTION_TERMS, "change in velocity", "velocity change",
                                         *(f"signed {target}" for target in _SIGNED_TARGETS)]
        problem["worksheet_organizer"] = organizer_groups({**problem, "problem_type": kind})
