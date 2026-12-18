"""Reading directions and blank planning fields for the sticking collision ledger."""


def organizer_groups(givens):
    """Leave space for the arithmetic behind the ledger and shared velocity."""
    return [
        ("Before the collision", [f"Cart {cart} momentum calculation" for cart in givens]),
        ("After the carts stick", ["Combined mass (kg)", "Shared velocity calculation"]),
    ]


def prepare_section(section, kind):
    """Keep the same ledger in both reading versions."""
    section["simple_instructions"] = (
        "Cart A starts left of cart B. They collide and stick. Ignore external horizontal impulse. "
        "Right is positive. Fill in the momentum ledger."
    )
    section["emphasis_terms"] = [
        "collide and stick", "external horizontal impulse", "right as positive", "right is positive",
    ]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(problem["board_givens"])
