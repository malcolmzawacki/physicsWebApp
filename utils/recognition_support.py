"""Optional planning and reading support for identifying forces."""


# Keep every modeled interaction and condition from the published cases.
_SHORT_SITUATIONS = {
    "book_rest": "A book rests on a level desk near Earth's surface. There is no sideways push or pull. Ignore air forces.",
    "book_push": "A hand pushes a book sideways on a rough, level desk near Earth's surface. Static friction keeps the book at rest. Ignore air forces.",
    "puck_coast": "A puck glides right on level, frictionless ice near Earth's surface. The stick no longer touches it. Ignore air resistance. No rope or spring is attached.",
    "crate_slide": "A person lets go of a crate. It slides right on a rough, level floor near Earth's surface. Kinetic friction slows it. Ignore air resistance. No rope or spring is attached.",
    "lamp_hang": "A lamp hangs at rest from a taut cable near Earth's surface. It touches no wall or floor. Ignore air forces.",
    "bucket_lift": "A person lifts a bucket with a taut rope near Earth's surface. The bucket is off the ground. The person touches only the rope. Ignore air resistance.",
    "spring_hang": "A mass hangs at rest from a stretched vertical spring near Earth's surface. It touches no other objects. Ignore air forces.",
    "spring_cart": "A cart is on a level, frictionless track near Earth's surface. It is attached directly to a stretched horizontal spring. A hand has just let go. The spring is still stretched. Ignore air resistance.",
    "ball_rise": "A hand releases a ball near Earth's surface. It travels upward and touches nothing. Ignore air resistance.",
    "ball_drag": "A hand releases a ball near Earth's surface. It rises through still air and touches no solid object. Include air resistance.",
    "skydiver": "A skydiver and equipment fall at constant speed through still air near Earth's surface. The parachute is still closed. Include air resistance. Treat the person and equipment as one object. There is no external rope.",
    "probe_coast": "A probe coasts in empty space with its engine off. It is far from massive bodies, so ignore gravity. There is no gas, contact, rope, or spring.",
}

_CLUES = (
    "no longer touches", "no sideways push or pull", "rough", "taut cable",
    "taut rope", "touches only the rope", "stretched vertical spring",
    "stretched horizontal spring", "spring is still stretched", "touches nothing",
    "touches no solid object", "treat the person and equipment as one object",
    "ignore air forces", "ignore air resistance", "include air resistance",
    "engine off", "ignore gravity",
)


def organizer_groups():
    """Blank prompts that work even when there are no modeled interactions."""
    return [("Plan by interaction", ["Target object", "Objects it interacts with", "Interactions to ignore"])]


def prepare_section(section, kind):
    section["simple_instructions"] = "What acts on the target? Circle all correct choices, or write “none.”"
    for problem in section["problems"]:
        scenario_id = problem["worksheet_case"]["case_id"]
        situation = _SHORT_SITUATIONS.get(scenario_id)
        if situation:
            # Preserve the authored target line, including its exact object boundary.
            _, target = problem["question"].rsplit("  \n", 1)
            problem["simple_question"] = f"{situation}  \n{target}"
        problem["emphasis_terms"] = _CLUES
        problem["worksheet_organizer"] = organizer_groups()
