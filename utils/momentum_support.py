"""Reading support for the single-object Momentum worksheet."""

from utils.quantities import PROFILES, QUANTITIES


def prepare_section(section, kind):
    """Keep each mixed question's target alongside its two given quantities."""
    if kind != "Momentum":
        return

    roles = PROFILES["momentum"]
    for problem in section["problems"]:
        setup = problem["extras"]["setup"]
        lines = []
        for key, field in setup["fields"].items():
            if field["status"] == "given":
                role = roles[key]
                unit = QUANTITIES[role.quantity].unit.replace("Ns", "N·s")
                lines.append(f"{role.name} = {field['value']} {unit}")

        target, = setup["target_roles"]
        role = roles[target]
        unit = QUANTITIES[role.quantity].unit.replace("Ns", "N·s")
        lines.append(f"Find the {role.name.lower()} ({unit}).")
        problem["simple_question"] = "  \n".join(lines)
        if "moves at" in problem["question"]:
            problem["emphasis_terms"] = ["moves at"]
