"""Worksheet reading and optional planning support for the half-Atwood machine."""

KINETIC_DIRECTION = "The hanging object is moving downward."

_GIVENS = {
    "m1": ("Mass on table", "kg"),
    "m2": ("Hanging mass", "kg"),
    "mu_s": ("Coefficient of static friction", ""),
    "mu_k": ("Coefficient of kinetic friction", ""),
    "acceleration": ("Acceleration", "m/s²"),
    "tension": ("String tension", "N"),
}
_TARGETS = {
    "mass 1": "Mass on table (kg)",
    "mass 2": "Hanging mass (kg)",
    "coefficient": "Coefficient of kinetic friction",
    "coefficient of friction": "Coefficient of static friction",
    "acceleration": "Acceleration (m/s²)",
    "tension": "String tension (N)",
}


def _reading(problem):
    return problem.get("atwood_reading") or problem.get("extras", {}).get("atwood_reading")


def organizer_groups(problem):
    """Label blank observations and planning fields using only disclosed givens."""
    reading = _reading(problem)
    if not reading:
        return []
    given = []
    for key, value in reading["given"].items():
        if value is not None:
            quantity, unit = _GIVENS[key]
            given.append(f"{quantity} ({unit})" if unit else quantity)
    return [
        ("Given information", given),
        ("Plan the force balance", ["Forces along the table", "Forces on the hanging mass", "Motion or equilibrium"]),
        ("Find", [_TARGETS[key] for key in reading["targets"]]),
    ]


def _display(key, value):
    return f"{value:g}" if key in ("m1", "m2") else f"{value:.4f}"


def _mass_label(key, names):
    location = "on table" if key == "m1" else "hanging"
    return f"{names[key]} mass ({location})"


def prepare_section(section, kind):
    """Write short prompts from the exact printed quantities and target roles."""
    kinetic = kind == "Kinetic Friction Half Atwood"
    if kinetic:
        section["section_instructions"] = " ".join(filter(None, (
            section.get("section_instructions"), KINETIC_DIRECTION,
        )))
        section.setdefault("emphasis_terms", []).append("moving downward")
    for problem in section["problems"]:
        reading = _reading(problem)
        if not reading:
            continue
        given = {key: value for key, value in reading["given"].items() if value is not None}
        targets = reading["targets"]
        if kind == "Static Friction Half Atwood":
            condition = (
                "Static friction holds the system at rest." if targets == ["tension"]
                else "Static friction is just strong enough to hold the system at rest."
            )
        elif kind == "Frictionless Half Atwood":
            condition = "Ignore friction."
        else:
            condition = "Kinetic friction acts on the mass on the table."
        names = reading.get("objects", {})
        if names:
            connection = (
                f"The {names['m1']} is on a level table. A string connects it to the hanging {names['m2']}."
            )
        else:
            connection = "A string connects a mass on a level table to a hanging mass."
        lines = [connection, condition]
        if kinetic:
            problem["question"] = problem["question"].removeprefix(KINETIC_DIRECTION + " ")
        for key, value in given.items():
            quantity, unit = _GIVENS[key]
            if key in names:
                label = _mass_label(key, names)
                quantity = label[0].upper() + label[1:]
            amount = f"{_display(key, value)} {unit}".rstrip()
            lines.append(f"{quantity} = {amount}.")
        labels = []
        for target in targets:
            mass = {"mass 1": "m1", "mass 2": "m2"}.get(target)
            if mass in names:
                labels.append(f"{_mass_label(mass, names)} (kg)")
            else:
                label = _TARGETS[target]
                labels.append(label[0].lower() + label[1:])
        task = " and ".join(labels)
        lines.append(f"Find the {task}.")
        problem["simple_question"] = "  \n".join(lines)
        problem["emphasis_terms"] = [
            "at rest", "just strong enough", "just high enough", "ignore friction", "negligible friction",
            *[_display(key, given[key]) for key in ("mu_s", "mu_k") if key in given],
        ]
        problem["worksheet_organizer"] = organizer_groups(problem)
