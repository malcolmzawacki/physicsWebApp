"""Planning and worksheet reading support for force and acceleration ranking."""
from utils.force_ranking import COMPARISONS


def organizer_groups(quantity, comparison):
    """Give students room to record comparable values for all four cases."""
    if comparison == COMPARISONS[0]:
        caption = f"{quantity} magnitudes to compare"
    else:
        caption = f"Signed {quantity.lower()} values to compare"
    return [(caption, ["Cases A and B", "Cases C and D"])]


def prepare_section(section, kind):
    quantity, comparison, _, _ = kind.split(" / ")
    if comparison == COMPARISONS[0]:
        target = f"{quantity.lower()} magnitudes"
        direction = "Compare sizes. Ignore signs."
    else:
        target = f"signed {quantity.lower()}"
        direction = "Right is positive. Left is negative."
    section["simple_instructions"] = (
        f"Rank {target}, greatest to least. {direction} Use ‘=’ for ties. "
        "Level tracks. No friction or air resistance. P pushes right. T pulls left. "
        "N and W balance vertically. All arrows share a scale."
    )
    section["emphasis_terms"] = [
        quantity, comparison, target, "greatest to least", "group equal values",
        "compare sizes", "ignore signs", "right is positive", "left is negative", "ties",
    ]
    for problem in section["problems"]:
        problem["worksheet_organizer"] = organizer_groups(quantity, comparison)
