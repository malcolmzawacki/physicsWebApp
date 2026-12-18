"""Reading cues and blank planning fields for numerical collisions."""


_FINAL_FIELDS = {
    "Elastic Collision": (
        "Object 1 final velocity (m/s)",
        "Object 1 final momentum (kg·m/s)",
        "Object 2 final velocity (m/s)",
    ),
    "Inelastic Collision": (
        "Combined mass (kg)",
        "Total initial momentum (kg·m/s)",
        "Shared final velocity (m/s)",
    ),
}


def organizer_groups(problem):
    """Give each object its own space for signed velocity and momentum."""
    final_fields = _FINAL_FIELDS.get(problem.get("problem_type"))
    if final_fields is None:
        return []
    return [
        ("Object 1 before the collision", ["Mass (kg)", "Initial velocity (m/s)", "Initial momentum (kg·m/s)"]),
        ("Object 2 before the collision", ["Mass (kg)", "Initial velocity (m/s)", "Initial momentum (kg·m/s)"]),
        ("After the collision", list(final_fields)),
    ]


def prepare_section(section, kind):
    """Highlight the collision setup and attach the matching blank plan."""
    for problem in section["problems"]:
        problem["emphasis_terms"] = ["head-on", "catches up to", "afterward"]
        problem["worksheet_organizer"] = organizer_groups({"problem_type": kind})
