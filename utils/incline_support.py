"""Planning fields and shorter wording for inclined plane problems."""


_CONDITIONS = {
    "Static Incline": "rests on a ramp",
    "Frictionless Incline": "accelerates down a ramp",
    "Kinetic Friction Incline": "slides downhill on a ramp with friction",
}
_GIVEN_LABELS = {
    "Mass": "Mass (kg)",
    "Incline angle": "Incline angle (°)",
    "Downhill acceleration": "Downhill acceleration (m/s²)",
}
_FRICTION_FIELDS = {
    "Static Incline": ["Static friction at the threshold (N)"],
    "Frictionless Incline": ["Net force along the ramp (N)"],
    "Kinetic Friction Incline": ["Kinetic friction (N)", "Net force along the ramp (N)"],
}


def organizer_groups(problem):
    """Build empty planning fields from the case type and displayed quantities."""
    incline = problem.get("incline") or problem.get("extras", {}).get("incline")
    kind = problem.get("problem_type")
    if not incline or kind not in _CONDITIONS:
        return []
    labels = [_GIVEN_LABELS.get(label, label) for label in incline["given"]]
    return [
        ("Given information", labels),
        ("Weight and normal force", ["Weight along the ramp (N)", "Normal force (N)"]),
        ("Forces along the ramp", _FRICTION_FIELDS[kind].copy()),
    ]


def prepare_section(section, kind):
    """Keep the force conditions and exact displayed values in both reading modes."""
    for problem in section["problems"]:
        incline = problem["extras"]["incline"]
        noun = incline.get("object", "object")
        article = "An" if noun[0].lower() in "aeiou" else "A"
        givens = ". ".join(f"{label} = {value}" for label, value in incline["given"].items())
        problem["simple_question"] = f"{article} {noun} {_CONDITIONS[kind]}. {givens}. {incline['target']}"
        problem["emphasis_terms"] = [
            "maximum angle", "steepest angle", "minimum coefficient of static friction",
            "smallest coefficient of static friction", "accelerates down", "slides downhill", "rests on a ramp",
        ] + [value for label, value in incline["given"].items() if label.startswith("Coefficient")]
        problem["worksheet_organizer"] = organizer_groups({**problem, "problem_type": kind})
