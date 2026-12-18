"""Worksheet reading support using Newton's Second Law organizer metadata."""

from utils.quantities import PROFILES, QUANTITIES


def _given_line(label, value, unit=""):
    return f"{label} = {value:.2f} {unit}".rstrip() + "."


def _easy_lines(setup):
    roles = PROFILES[setup["profile"]]
    givens = [
        _given_line(roles[key].name, field["value"], QUANTITIES[roles[key].quantity].unit)
        for key, field in setup["fields"].items()
        if field["status"] == "given"
    ]
    targets = [roles[key].name.lower() for key in setup["target_roles"]]
    return givens, targets


def _friction_lines(plan):
    givens = []
    for label, value in plan["given"].items():
        name, _, unit = label.partition(" (")
        givens.append(_given_line(name, value, unit.removesuffix(")")))
    targets = [label.partition(" (")[0].lower() for label in plan["targets"]]
    return givens, targets


def prepare_section(section, kind):
    """Use the same visible givens, targets and organizer in both print modes."""
    if kind != "Newton's Second Law":
        return
    for problem in section["problems"]:
        extras = problem["extras"]
        terms = []
        if plan := extras.get("force_plan"):
            givens, targets = _friction_lines(plan)
            if "Coefficient of friction" in plan["given"]:
                terms.append(f"{plan['given']['Coefficient of friction']:.2f}")
            section["simple_instructions"] = (
                "The object slides on level ground. The applied force is horizontal "
                "and points in the direction of motion. Use g = 10 m/s²."
            )
            section["emphasis_terms"] = ["level ground"]
        else:
            givens, targets = _easy_lines(extras["setup"])
        task = f"Find the {' and the '.join(targets)}."
        problem["simple_question"] = "  \n".join([*givens, task])
        if "acceleration" in targets:
            terms.append("resulting acceleration")
        problem["emphasis_terms"] = [*targets, *terms]
