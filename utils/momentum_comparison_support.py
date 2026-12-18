"""Reading cues and blank momentum calculations for the three-cart ranking."""


def organizer_groups(givens):
    """Give students a calculation field for each cart in the comparison."""
    return [("Signed momentum (kg·m/s)", [f"Cart {cart}" for cart in givens])]


def prepare_section(section, kind):
    """Keep tied ranks and the direction convention in the shorter directions."""
    section["simple_instructions"] = (
        "Rank momentum magnitudes from greatest (1) to least. Ties share a rank. "
        "Use the next rank after a tie. Right is positive. Circle one choice per part."
    )
    section["emphasis_terms"] = [
        "momentum magnitudes", "same rank", "ties share a rank", "right is positive",
    ]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(problem["board_givens"])
