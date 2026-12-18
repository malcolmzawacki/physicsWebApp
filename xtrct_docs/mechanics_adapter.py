"""Worksheet-only directions and concise alternatives for Kinematics and Dynamics."""
from utils.quantities import PROFILES, QUANTITIES


def _simple_setup(setup):
    roles = PROFILES[setup["profile"]]
    facts = []
    for key, field in setup["fields"].items():
        if field["status"] == "given":
            unit = QUANTITIES[roles[key].quantity].unit
            facts.append(f"{roles[key].name} = {field['value']} {unit}.")
        elif field["status"] == "implied":
            facts.append("Starts at rest." if key == "vi" else "Ends at rest.")
    target = roles[setup["target_roles"][0]].name.lower()
    return " ".join(facts) + f" Find the {target}."


def _simple_projectile(plan, scene):
    labels = {"h": ("Cliff height", "m"), "vx": ("Launch speed", "m/s"),
              "vi": ("Launch speed", "m/s"), "vf": ("Landing speed", "m/s"),
              "ai": ("Launch angle", "°"), "af": ("Landing angle", "°"),
              "x": ("Horizontal distance", "m"), "hmax": ("Maximum height", "m"),
              "back": ("Launch distance behind the cliff edge", "m"),
              "tlevel": ("Time to return to launch height", "s"),
              "tfirst": ("Time to first reach cliff height", "s"),
              "inroad": ("Landing distance beyond the edge", "m")}
    facts = []
    if scene == "up":
        labels["x"] = ("Launch distance from the cliff base", "m")
        facts.append("The object lands on the cliff as it descends." if "inroad" in plan["givens"]
                     else "The object lands on the cliff edge as it descends.")
    elif scene == "down":
        labels["x"] = ("Landing distance from the cliff base", "m")
        facts.append("Launch from behind the cliff edge." if "back" in plan["targets"]
                     else "Launch from the cliff edge.")
    for key, value in plan["givens"].items():
        name, unit = labels[key]
        facts.append(f"{name} = {value}{'' if unit == '°' else ' '}{unit}.")
    targets = " and ".join(labels[k][0].lower() for k in plan["targets"])
    return " ".join(facts) + f" Find the {targets}."


def prepare_mechanics_section(section, activity, kind):
    """Move only authored, invariant directions to the section before diagrams are cleared."""
    problems = section["problems"]
    directions = ""
    if activity == "Recognizing Forces":
        directions = "Which forces act on each target? Select all that apply or write “none.”"
    elif activity in ("Match the Free-Body Diagram", "Free-Body Diagram Builder"):
        action = "Choose" if activity == "Match the Free-Body Diagram" else "Draw and label"
        directions = (f"{action} the free-body diagram for each target. Compare opposing arrows on the "
                      "same axis. Exact length ratios are optional.")
    elif activity == "Change of State":
        directions = ("The cart stays on a level, frictionless track. Ignore air resistance. "
                      "Change exactly one interaction. Select all valid changes.")
    elif activity == "Net Force and Acceleration Ranking":
        quantity, comparison, *_ = kind.split(" / ")
        directions = (f"Rank {quantity.lower()} by {comparison.lower()} from greatest to least. "
                      "Group equal values. Right is positive. The carts are on level, frictionless tracks. "
                      "Ignore air resistance. P pushes right and T pulls left. N and W balance vertically. "
                      "All arrows use the same scale.")
    elif activity == "Types of Motion Graphs":
        from utils.graph_reading_support import prepare_section
        prepare_section(section, kind)
    elif activity == "Matching Motion Graphs":
        from utils.graph_matching_support import prepare_section
        prepare_section(section, kind)
    elif activity == "Distance & Displacement":
        from utils import distance_support
        directions = ("Find the total distance, the magnitude of the net displacement and its direction. "
                      "For zero displacement, write “none” for direction.")
        for p in problems:
            steps = [f"{length} m {direction.lower()}" for direction, length in p["diagram_data"]]
            p["question"] = "An object moves " + ", then ".join(steps) + "."
            p["simple_question"] = "  \n".join(f"Step {i}: {step}" for i, step in enumerate(steps, 1))
        distance_support.prepare_section(section, kind)
    elif activity == "Relative Motion":
        from utils import relative_support
        relative_support.prepare_section(section, kind)
    elif activity == "Constant Motion" and kind != "Constant Speed":
        from utils import trip_support
        trip_support.prepare_section(section, kind)
    elif activity == "Accelerated Motion":
        directions = "Assume constant acceleration. Take right as positive."
    elif activity == "Projectiles":
        directions = "Ignore air resistance. Use g = 10 m/s². Measure angles from the horizontal."
        if kind == "Type 1":
            directions += " Each object launches horizontally from a cliff."
        elif kind == "Type 2":
            directions += " Each object lands at its launch height."
            for p in problems:
                p["question"] = p["question"].removesuffix(" It lands at the same height it was launched from.")
        for p in problems:
            p["simple_question"] = _simple_projectile(p["extras"]["projectile_plan"], p["diagram_data"]["scene"])
    elif activity == "Newton's Second Law" and "force_plan" in problems[0]["extras"]:
        directions = ("Each object slides on level ground. The applied force acts horizontally in the "
                      "direction of motion. Use g = 10 m/s².")
        for p in problems:
            p["question"] = p["question"].removesuffix(
                " The object slides on level ground, with a horizontal applied force in the direction of motion.")
    elif activity == "Tension":
        directions = "Find the tension in each wire. Measure angles from the horizontal. Use g = 10 m/s²."
        for p in problems:
            p["worksheet_question"] = p["worksheet_question"].removesuffix(" Find the tension in each wire.")
    elif activity in ("Atwood Machines", "Inclined Planes"):
        directions = "Use g = 10 m/s²."
        if kind == "Frictionless Incline":
            directions += " Ignore friction."

    if directions:
        section["section_instructions"] = directions
    if activity == "Center of Mass":
        from utils import center_mass_support
        center_mass_support.prepare_section(section, kind)
    elif activity == "Tension":
        from utils import tension_support
        tension_support.prepare_section(section, kind)
    elif activity == "Atwood Machines":
        from utils import atwood_support
        atwood_support.prepare_section(section, kind)
    elif activity == "Inclined Planes":
        from utils import incline_support
        incline_support.prepare_section(section, kind)
    elif activity == "Centripetal Force":
        from utils import centripetal_support
        centripetal_support.prepare_section(section, kind)
    elif activity == "Newton's Second Law":
        from utils import newton_support
        newton_support.prepare_section(section, kind)
    elif activity == "Recognizing Forces":
        from utils import recognition_support
        recognition_support.prepare_section(section, kind)
    elif activity == "Match the Free-Body Diagram":
        from utils import diagram_match_support
        diagram_match_support.prepare_section(section, kind)
    elif activity == "Free-Body Diagram Builder":
        from utils import diagram_builder_support
        diagram_builder_support.prepare_section(section, kind)
    elif activity == "Force and Motion Matching":
        from utils import motion_match_support
        motion_match_support.prepare_section(section, kind)
    elif activity == "Change of State":
        from utils import force_change_support
        force_change_support.prepare_section(section, kind)
    elif activity == "Net Force and Acceleration Ranking":
        from utils import ranking_support
        ranking_support.prepare_section(section, kind)
    elif activity in ("Accelerated Motion", "Constant Motion"):
        for p in problems:
            setup = p.get("extras", {}).get("setup")
            if setup:
                p["simple_question"] = _simple_setup(setup)
